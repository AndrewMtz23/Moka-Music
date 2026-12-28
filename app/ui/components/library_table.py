"""Native library columns with stable path identity and incremental updates."""

# ttk.Treeview already includes Tk's native geometry and event mixins.
# pylint: disable=too-many-ancestors

import tkinter as tk
from tkinter import ttk

from ..tokens import LIBRARY_COLUMNS


class LibraryTable(ttk.Treeview):
    """Keep legacy values[0:2] as number/path while exposing work columns."""

    def __init__(self, parent: tk.Misc, *, checkboxes: bool = False, **kwargs) -> None:
        self.checkboxes = checkboxes
        columns = ("num", "path", "title", "artist", "status", "checked")
        visible = (
            ("checked", "num", "title", "artist", "status") if checkboxes else ("num", "title", "artist", "status")
        )
        super().__init__(
            parent, columns=columns, displaycolumns=visible, show="headings", selectmode="extended", **kwargs
        )
        self._rows: dict[str, dict[str, object]] = {}
        for name, width in LIBRARY_COLUMNS.items():
            self.column(
                name,
                width=width,
                minwidth=width,
                stretch=name in ("title", "artist", "status"),
                anchor="center" if name in ("checked", "num") else "w",
            )
        self.heading("checked", text="☐", command=self.toggle_all)
        self.bind("<<TreeviewSelect>>", self._sync_checks, add="+")
        self.bind("<Button-1>", self._click_check, add="+")
        self.bind("<space>", self._space)

    def sync_items(self, items: list[dict[str, object]]) -> None:
        """Update only changed rows, preserving selection/focus by full path."""
        rows = {"track:" + str(item["values"][1]): dict(item) for item in items if "placeholder" not in item["tags"]}
        if rows == self._rows and tuple(rows) == self.get_children():
            return
        previous = self.get_children()
        top = ""
        if previous:
            top = previous[min(len(previous) - 1, int(self.yview()[0] * len(previous)))]
        fraction = self.yview()[0]
        for item_id in self._rows.keys() - rows.keys():
            self.delete(item_id)
        for index, (item_id, item) in enumerate(rows.items()):
            if not self.exists(item_id):
                self.insert("", index, iid=item_id, **item)
            elif self._rows.get(item_id) != item:
                self.item(item_id, **item)
            if self.index(item_id) != index:
                self.move(item_id, "", index)
        self._rows = rows
        if top in rows:
            self.yview_moveto(self.index(top) / max(1, len(rows)))
        else:
            self.yview_moveto(fraction)
        self._sync_checks()

    def selection_clear(self, first=0, last=None, **kwargs) -> None:
        """Support existing Listbox-style clearing while selection uses row IDs."""
        if kwargs:
            super().selection_clear(**kwargs)
        elif last == "end":
            self.selection_remove(self.selection())
        elif self.exists(str(first)):
            self.selection_remove(str(first))
        self._sync_checks()

    select_clear = selection_clear

    def toggle_check(self, item_id: str) -> None:
        """Checkboxes and Ctrl/Shift selection change the same native state."""
        if not self.exists(item_id):
            return
        if item_id in self.selection():
            self.selection_remove(item_id)
        else:
            self.selection_add(item_id)
        self.focus(item_id)
        self._sync_checks()

    def toggle_all(self) -> None:
        """Toggle every visible song without selecting filtered-out rows."""
        children = self.get_children()
        if children and set(self.selection()) == set(children):
            self.selection_remove(children)
        else:
            self.selection_set(children)
        self._sync_checks()

    def _sync_checks(self, _event=None) -> None:
        if not self.checkboxes:
            return
        selected = set(self.selection())
        for item_id in self.get_children():
            value = "☑" if item_id in selected else "☐"
            if self.set(item_id, "checked") != value:
                self.set(item_id, "checked", value)
        self.heading("checked", text="☑" if selected and len(selected) == len(self.get_children()) else "☐")

    def _click_check(self, event: tk.Event) -> str | None:
        if (
            self.checkboxes
            and self.identify_column(event.x) == "#1"
            and self.identify_region(event.x, event.y) == "cell"
        ):
            self.toggle_check(self.identify_row(event.y))
            return "break"
        return None

    def _space(self, _event: tk.Event) -> str | None:
        if self.checkboxes:
            self.toggle_check(self.focus())
            return "break"
        return None
