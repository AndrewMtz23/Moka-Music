"""Compact library navigation and review controls for the native table."""

import tkinter as tk
from pathlib import PureWindowsPath
from tkinter import ttk
from typing import Callable

from ..services.library_review_service import review_summary
from ..ui.tokens import SPACING
from ..ui_helpers.widgets import ToolTip


class LibraryChrome:
    """Present cached review counts and keep transfer actions honest."""

    def __init__(self, bundle, controller, *, is_main: bool, translator: Callable[..., str], on_refresh) -> None:
        self.bundle = bundle
        self.controller = controller
        self.is_main = is_main
        self.t = translator
        self.on_refresh = on_refresh
        self.snapshot: dict[str, tuple[str, ...]] = {}
        self.segment_buttons: dict[str, ttk.Button] = {}
        self.summary_buttons: dict[str, ttk.Button] = {}
        toolbar = bundle.select_button.master
        self.total_label = ttk.Label(toolbar)
        self.base_title = str(bundle.frame.cget("text"))
        self.more = ttk.Menubutton(toolbar, text="⋯", width=5, takefocus=True)
        self.more.pack(side="right")
        self.more_menu = tk.Menu(self.more, tearoff=False)
        self.more.configure(menu=self.more_menu)
        self.more_tip = ToolTip(self.more, lambda: self.t("library.more_actions"))
        self.path_tip = ToolTip(bundle.select_button, lambda: controller.carpeta or self.t("button.select_folder"))
        self.more.bind("<FocusIn>", self.more_tip._schedule, add="+")
        self.more.bind("<FocusOut>", self.more_tip._hide, add="+")
        for widget in (bundle.clear_button, bundle.delete_button):
            widget.pack_forget()
        segments = ttk.Frame(bundle.frame)
        segments.grid(row=2, column=0, sticky="ew", pady=(0, SPACING[0]))
        for key in ("all", "with_warnings", "duplicates"):
            button = ttk.Button(
                segments, command=lambda key=key: self.choose_filter(key), style="Library.Secondary.TButton"
            )
            button.pack(side="left")
            self.segment_buttons[key] = button
        if not is_main:
            segments.grid_remove()
            review = ttk.Frame(bundle.frame)
            review.grid(row=2, column=0, sticky="ew", pady=(0, SPACING[0]))
            for index, (state, filter_key) in enumerate(
                (("duplicate", "duplicates"), ("metadata", "metadata_review"), ("irregular_name", "irregular_name"))
            ):
                button = ttk.Button(
                    review, command=lambda key=filter_key: self.choose_filter(key), style="Library.Secondary.TButton"
                )
                button.grid(row=0, column=index, sticky="ew")
                review.columnconfigure(index, weight=1)
                self.summary_buttons[state] = button
        self.selection_label = ttk.Label(bundle.action_button.master, anchor="w")
        self.selection_label.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(SPACING[0], 0))
        bundle.tree.bind("<<TreeviewSelect>>", lambda _event: self.refresh_selection(), add="+")
        bundle.tree.bind("<F5>", lambda _event: bundle.refresh_button.invoke(), add="+")
        self.refresh(translator)

    def choose_filter(self, key: str) -> None:
        """Use the same filter variable as the advanced filter selector."""
        self.bundle.filter_var.set(self.t(f"filter.{key}"))
        self.on_refresh(self.controller, self.bundle.tree)

    def refresh(self, translator: Callable[..., str]) -> None:
        """Refresh text and review snapshot after a library change, never on selection."""
        self.t = translator
        bundle = self.bundle
        folder = self.controller.carpeta
        path = PureWindowsPath(folder) if folder else None
        caption = f"{path.parent.name} › {path.name} ⌄" if path else self.t("button.select_folder")
        bundle.select_button.configure(text=caption)
        self.total_label.configure(text=self.t("library.total", count=len(self.controller.archivos)))
        title = self.t("panel.main_library" if self.is_main else "panel.incoming_library")
        bundle.frame.configure(text=f"{title} · {self.total_label.cget('text')}")
        self.more_menu.delete(0, "end")
        self.more_menu.add_command(label=self.t("button.close_folder"), command=bundle.clear_button.invoke)
        self.more_menu.add_command(label=self.t("library.delete_selection"), command=bundle.delete_button.invoke)
        for key, button in self.segment_buttons.items():
            button.configure(text=self.t(f"filter.{key}"))
            button.state(["pressed"] if bundle.filter_var.get() == self.t(f"filter.{key}") else ["!pressed"])
        self.snapshot = self.controller.review_snapshot() if folder else {}
        counts = review_summary(self.snapshot.values())
        for state, button in self.summary_buttons.items():
            button.configure(text=f"{counts.get(state, 0)} · {self.t(f'library.issue.{state}')}")
        self.refresh_selection()

    def refresh_selection(self) -> None:
        """Update cheap selection feedback; batch movement belongs to phase 04."""
        bundle = self.bundle
        selected = [bundle.tree.item(item, "tags")[0] for item in bundle.tree.selection()]
        count = len(selected)
        move = bundle.transfer_button if self.is_main else bundle.action_button
        if move is not None:
            move.state(["!disabled"] if count == 1 else ["disabled"])
        if count > 1:
            text = self.t("library.single_move_hint", count=count)
        elif count:
            warning = any(self.snapshot.get(name, ("ready",)) != ("ready",) for name in selected)
            text = self.t("library.selection_warning" if warning else "library.selection_ready", count=count)
        else:
            text = self.t("library.selection_empty")
        self.selection_label.configure(text=text)
