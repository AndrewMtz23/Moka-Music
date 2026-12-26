"""Reusable scrollable modal with deliberate keyboard and focus behavior."""

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ...i18n import I18n
from ...ui_helpers import window_geometry
from ..tokens import BASE_FONT_PT, DIALOG_SIZE, FONT_HEADING, FONT_UI, SPACING
from .base import ThemedComponent, focused_widget
from .controls import Button


class DialogoBase(ThemedComponent, tk.Toplevel):
    """Compose content in body, then call open with an optional initial focus."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        title: str,
        primary_text: str,
        command: Callable[[], None],
        subtitle: str = "",
        translate: Callable[..., str] | None = None,
    ) -> None:
        super().__init__(parent)
        self.withdraw()
        self.title(title)
        self.transient(parent.winfo_toplevel())
        self.translate = translate or I18n().t
        self._previous_grab = None
        self._previous_focus = None
        self._opened = False
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.heading = tk.Label(self, text=title, anchor="w", font=(FONT_HEADING, BASE_FONT_PT))
        self.heading.pack(fill="x", padx=SPACING[4], pady=(SPACING[4], SPACING[0]))
        self.subtitle = tk.Label(self, text=subtitle, anchor="w", justify="left", font=(FONT_UI, BASE_FONT_PT))
        self.subtitle.pack(fill="x", padx=SPACING[4], pady=(0, SPACING[2]))
        self.content = ttk.Frame(self)
        self.content.pack(fill="both", expand=True, padx=SPACING[4])
        self.canvas = tk.Canvas(self.content, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.content, orient="vertical", command=self.canvas.yview)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.body = ttk.Frame(self.canvas)
        self._body_window = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize_body)
        self.actions = ttk.Frame(self, padding=SPACING[4])
        self.actions.pack(side="bottom", fill="x", before=self.content)
        self.primary_button = Button(self.actions, text=primary_text, command=command)
        self.primary_button.pack(side="right")
        self.cancel_button = Button(
            self.actions, text=self.translate("dialog.button_cancel"), variant="secondary", command=self.close
        )
        self.cancel_button.pack(side="right", padx=SPACING[1])
        self.bind("<Escape>", self._escape)
        self.bind("<Return>", self._enter)
        self.bind("<KP_Enter>", self._enter)
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<FocusIn>", self._reveal_focus, add="+")
        self.watch_theme()

    def open(self, initial_focus: tk.Misc | None = None) -> None:
        """Show centered, acquire the modal grab, and focus the first field."""
        if self._opened:
            return
        self._opened = True
        self._previous_grab = self.grab_current()
        self._previous_focus = focused_widget(self)
        self.update_idletasks()
        parent = self.master.winfo_toplevel()
        left, top, right, bottom = window_geometry.monitor_work_area(parent)
        margin, title_space = SPACING[2], SPACING[5] * 2
        width = min(DIALOG_SIZE[0], right - left - margin * 2)
        height = min(DIALOG_SIZE[1], bottom - top - title_space - margin)
        x = max(left + margin, min(right - width - margin, parent.winfo_rootx() + (parent.winfo_width() - width) // 2))
        y = max(
            top + title_space,
            min(bottom - height - margin, parent.winfo_rooty() + (parent.winfo_height() - height) // 2),
        )
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.deiconify()
        self.wait_visibility()
        self.update_idletasks()
        self.grab_set()
        if initial_focus is None:
            pending = list(self.body.winfo_children())
            while pending:
                widget = pending.pop(0)
                if widget.winfo_class() in ("Entry", "TEntry", "Text", "TCombobox", "Spinbox", "TSpinbox"):
                    disabled = (
                        widget.instate(["disabled"])
                        if isinstance(widget, ttk.Widget)
                        else str(widget.cget("state")) == "disabled"
                    )
                    if widget.winfo_viewable() and not disabled:
                        initial_focus = widget
                        break
                pending[0:0] = widget.winfo_children()
        fallback = self.cancel_button if str(self.primary_button.cget("state")) == "disabled" else self.primary_button
        (initial_focus or fallback).focus_set()

    def close(self) -> None:
        """Close and restore the previous modal/focus, including nested dialogs."""
        if not self.winfo_exists():
            return
        self.grab_release()
        self.destroy()
        if self._previous_grab is not None and self._previous_grab.winfo_exists():
            self._previous_grab.grab_set()
        if self._previous_focus is not None and self._previous_focus.winfo_exists():
            self._previous_focus.focus_set()

    def _enter(self, event: tk.Event) -> str | None:
        if isinstance(event.widget, tk.Text):
            return None
        if isinstance(event.widget, (tk.Button, ttk.Button)):
            if str(event.widget.cget("state")) != "disabled":
                event.widget.invoke()
        elif str(self.primary_button.cget("state")) != "disabled":
            self.primary_button.invoke()
        return "break"

    def _escape(self, _event: tk.Event) -> str:
        self.close()
        return "break"

    def _resize_body(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self._body_window, width=event.width)
        self.subtitle.configure(wraplength=max(1, event.width))

    def _wheel(self, event: tk.Event) -> str | None:
        if isinstance(event.widget, (tk.Text, tk.Listbox, ttk.Combobox)):
            return None
        if self.body.winfo_reqheight() > self.canvas.winfo_height():
            self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _reveal_focus(self, event: tk.Event) -> None:
        widget = event.widget
        if not str(widget).startswith(str(self.body) + "."):
            return
        top = widget.winfo_rooty() - self.body.winfo_rooty()
        total = max(1, self.body.winfo_height())
        start = self.canvas.canvasy(0)
        if top < start or top + widget.winfo_height() > start + self.canvas.winfo_height():
            self.canvas.yview_moveto(top / total)

    def refresh_theme(self) -> None:
        colors = self.palette
        self.configure(background=colors["surface"])
        self.canvas.configure(background=colors["surface"])
        self.heading.configure(background=colors["surface"], foreground=colors["text"])
        self.subtitle.configure(background=colors["surface"], foreground=colors["text_secondary"])
