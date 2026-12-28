"""Focusable toast windows around the deterministic notification service."""

import time
import tkinter as tk
from collections.abc import Callable

from ...i18n import I18n
from ...services.notification_service import GestorAvisos, Notification
from ...ui_helpers.window_geometry import monitor_work_area
from ..tokens import BASE_FONT_PT, COMPONENT_BORDER, FONT_UI, SPACING, TOAST_WIDTH
from .base import ThemedComponent, focused_widget
from .controls import Button


class ToastView(ThemedComponent, tk.Toplevel):
    """Nonmodal notification; focus changes only when explicitly requested."""

    def __init__(self, host: "ToastHost", item: Notification) -> None:
        super().__init__(host.root)
        self.withdraw()
        self.host = host
        self.item = item
        self.overrideredirect(True)
        self.transient(host.root)
        self.attributes("-topmost", True)
        self.configure(highlightthickness=COMPONENT_BORDER, padx=SPACING[2], pady=SPACING[1])
        self.message_label = tk.Label(
            self, text=item.message, wraplength=TOAST_WIDTH, justify="left", anchor="w", font=(FONT_UI, BASE_FONT_PT)
        )
        self.message_label.grid(row=0, column=0, sticky="ew", padx=(0, SPACING[1]))
        self.close_button = Button(
            self,
            text=host.translate("component.close_notification"),
            variant="ghost",
            command=lambda: host.dismiss(item.id),
        )
        self.close_button.grid(row=0, column=1, sticky="ne")
        self.action_button = None
        if item.action is not None:
            self.action_button = Button(
                self, text=item.action_label, variant="secondary", command=lambda: host.activate(item.id)
            )
            self.action_button.grid(row=1, column=0, sticky="w", pady=SPACING[1])
        self.progress = tk.Canvas(self, height=SPACING[0], highlightthickness=0)
        if item.remaining is not None:
            self.progress.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(SPACING[1], 0))
        self.columnconfigure(0, weight=1)
        self.bind("<Escape>", lambda _event: self._dismiss())
        self.bind("<Return>", self._enter)
        self.bind("<F8>", lambda _event: host.focus_latest())
        for sequence in ("<Enter>", "<Leave>", "<FocusIn>", "<FocusOut>"):
            self.bind(sequence, lambda _event: host.interaction_changed(), add="+")
        self.watch_theme()

    def _dismiss(self) -> str:
        self.host.dismiss(self.item.id)
        return "break"

    def _enter(self, event: tk.Event) -> str:
        if isinstance(event.widget, tk.Button) and str(event.widget.cget("state")) != "disabled":
            event.widget.invoke()
        return "break"

    def refresh_theme(self) -> None:
        colors = self.palette
        self.configure(background=colors["surface"], highlightbackground=colors.get(self.item.kind, colors["border"]))
        self.message_label.configure(background=colors["surface"], foreground=colors["text"])
        self.progress.configure(background=colors["surface_alt"])
        self.draw_progress()

    def draw_progress(self) -> None:
        """Draw the remaining lifetime; persistent errors have no progress bar."""
        self.progress.delete("all")
        if self.item.remaining is not None:
            width = self.progress.winfo_width() * self.item.remaining / self.item.duration
            color = self.palette.get(self.item.kind, self.palette["primary"])
            self.progress.create_rectangle(0, 0, width, SPACING[0], fill=color, outline="")


class ToastHost:
    """One queue per owner; callbacks and the real clock remain in this adapter."""

    def __init__(
        self, root: tk.Misc, *, clock: Callable[[], float] = time.monotonic, translate: Callable[..., str] | None = None
    ) -> None:
        self.root = root
        self.clock = clock
        self.translate = translate or I18n().t
        self.manager = GestorAvisos()
        self.views: dict[int, ToastView] = {}
        self.after_id: str | None = None
        self._last_time = clock()
        self._previous_focus = None
        self._destroyed = False
        root.toast_host = self
        self._bindings = {
            "<Configure>": root.bind("<Configure>", self._owner_changed, add="+"),
            "<Map>": root.bind("<Map>", self._owner_changed, add="+"),
            "<Unmap>": root.bind("<Unmap>", self._owner_changed, add="+"),
            "<Destroy>": root.bind("<Destroy>", self._owner_destroyed, add="+"),
            "<F8>": root.bind("<F8>", lambda _event: self.focus_latest(), add="+"),
        }

    def show(self, message: str, **kwargs) -> Notification:
        """Queue and display without stealing focus from the current task."""
        self._advance()
        item = self.manager.show(message, **kwargs)
        self._update_pauses()
        self._render()
        self._schedule()
        return item

    def _advance(self) -> None:
        now = self.clock()
        self.manager.advance(max(0, (now - self._last_time) * 1000))
        self._last_time = now

    def tick(self) -> None:
        """Advance the injected clock and refresh the visible queue."""
        if self._destroyed:
            return
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self._advance()
        self._update_pauses()
        self._render()
        self._schedule()

    def _schedule(self) -> None:
        timed = any(item.remaining is not None for item in self.manager.visible)
        if self.after_id is None and timed and not self._destroyed:
            self.after_id = self.root.after(100, self.tick)

    def interaction_changed(self) -> None:
        """Account for elapsed time before changing cursor/focus pause reasons."""
        if self._destroyed:
            return
        self._advance()
        self._update_pauses()

    def _update_pauses(self) -> None:
        focused = str(self.root.tk.call("focus"))
        pointer = str(self.root.tk.call("winfo", "containing", *self.root.winfo_pointerxy()))
        for item in self.manager.visible:
            self.manager.set_paused(item.id, "owner_hidden", not self.root.winfo_viewable())
        for item_id, view in self.views.items():
            for reason, widget in (("hover", pointer), ("focus", focused)):
                within = widget == str(view) or widget.startswith(str(view) + ".")
                self.manager.set_paused(item_id, reason, within)

    def dismiss(self, notification_id: int) -> None:
        """Close manually, restoring focus only if the notification owned it."""
        self._advance()
        self.manager.close(notification_id)
        self._render()

    def activate(self, notification_id: int) -> None:
        """Claim once before invoking; failed actions become persistent errors."""
        self._advance()
        callback = self.manager.take_action(notification_id)
        self._render()
        if callback is not None:
            try:
                callback()
            except Exception as exc:
                self.show(self.translate("component.action_failed", error=str(exc)), kind="error")

    def focus_latest(self) -> str:
        """F8 enters the newest toast, then cycles through every visible toast."""
        if self.views:
            focused = focused_widget(self.root)
            views = list(self.views.values())
            current = next(
                (
                    index
                    for index, view in enumerate(views)
                    if focused is view or str(focused).startswith(str(view) + ".")
                ),
                None,
            )
            if current is None:
                self._previous_focus = focused
            view = views[-1 if current is None else (current - 1) % len(views)]
            (view.action_button or view.close_button).focus_force()
            self.interaction_changed()
        return "break"

    def _render(self) -> None:
        visible = {item.id: item for item in self.manager.visible}
        changed = self.views.keys() != visible.keys()
        for item_id in set(self.views) - visible.keys():
            view = self.views.pop(item_id)
            focused = focused_widget(self.root)
            restore = focused is view or str(focused).startswith(str(view) + ".")
            view.destroy()
            if restore and self._previous_focus is not None and self._previous_focus.winfo_exists():
                self._previous_focus.focus_force()
        for item in self.manager.visible:
            if item.id not in self.views:
                self.views[item.id] = ToastView(self, item)
        if changed:
            self._position()
        for view in self.views.values():
            view.draw_progress()

    def _position(self) -> None:
        if not self.root.winfo_viewable():
            for view in self.views.values():
                view.withdraw()
            return
        left, top, right, bottom = monitor_work_area(self.root)
        y = min(bottom, self.root.winfo_rooty() + self.root.winfo_height()) - SPACING[4]
        for view in reversed(tuple(self.views.values())):
            view.update_idletasks()
            width, height = view.winfo_reqwidth(), view.winfo_reqheight()
            x = max(left, min(right - width, self.root.winfo_rootx() + self.root.winfo_width() - width - SPACING[4]))
            y = max(top, y - height)
            view.geometry(f"+{x}+{y}")
            view.deiconify()
            y -= SPACING[1]

    def _owner_changed(self, event: tk.Event) -> None:
        if event.widget is self.root and not self._destroyed:
            self.interaction_changed()
            self._position()

    def _owner_destroyed(self, event: tk.Event) -> None:
        if event.widget is self.root:
            self.destroy()

    def destroy(self) -> None:
        """Release the owner's timers, bindings and windows during shutdown."""
        if self._destroyed:
            return
        self._destroyed = True
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        for sequence, binding in self._bindings.items():
            self.root.unbind(sequence, binding)
        for view in self.views.values():
            if view.winfo_exists():
                view.destroy()
        self.views.clear()
        self.root.toast_host = None
