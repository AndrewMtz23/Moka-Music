"""Stable library table identity and shared checkbox/native selection."""

import tkinter as tk
import unittest
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import patch

from app.ui.app_lifecycle import AppLifecycleMixin
from app.ui.components.library_table import LibraryTable
from app.ui.library_workflow import LibraryWorkflowMixin
from app.ui.theme import StyleManager
from app.utils.ui_formatting import filename_from_tree_item


def row(name, title=None):
    return {"text": title or name, "values": (1, f"C:/Music/{name}", title or name, "Artist", "Ready"), "tags": (name,)}


class LibraryTableTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.tree = LibraryTable(self.root, checkboxes=True)
        self.tree.pack(fill="both", expand=True)

    def test_rows_are_native_columns_and_keep_identity_when_reordered(self):
        self.assertIsInstance(self.tree, ttk.Treeview)
        self.tree.sync_items([row("a"), row("b"), row("c")])
        first, second, third = self.tree.get_children()
        self.tree.selection_set(first, second)
        self.tree.focus(second)
        self.tree.sync_items([row("c"), row("b", "Edited"), row("a")])
        self.assertEqual(self.tree.get_children(), (third, second, first))
        self.assertEqual(set(self.tree.selection()), {first, second})
        self.assertEqual(self.tree.focus(), second)
        self.assertEqual(self.tree.set(second, "title"), "Edited")
        self.assertEqual(self.tree.item(second)["values"][1], "C:/Music/b")

    def test_checkbox_and_native_multiselect_share_one_model(self):
        self.tree.sync_items([row("a"), row("b")])
        first, second = self.tree.get_children()
        self.tree.toggle_check(first)
        self.tree.toggle_check(second)
        self.assertEqual(set(self.tree.selection()), {first, second})
        self.root.update()
        self.assertEqual(self.tree.set(first, "checked"), "☑")
        self.tree.selection_remove(first)
        self.root.update()
        self.assertEqual(self.tree.set(first, "checked"), "☐")
        self.tree.selection_clear(0, "end")
        self.assertEqual(self.tree.selection(), ())

    def test_removed_rows_drop_selection_and_placeholder_is_not_selectable(self):
        self.tree.sync_items([row("a")])
        self.tree.selection_set(self.tree.get_children())
        self.tree.sync_items([])
        self.assertEqual(self.tree.selection(), ())
        self.tree.sync_items([{"text": "Empty", "values": ("", ""), "tags": ("placeholder",)}])
        self.assertEqual(self.tree.get_children(), ())

    def test_space_toggles_focused_row_without_losing_other_selections(self):
        self.root.deiconify()
        self.tree.sync_items([row("a"), row("b")])
        first, second = self.tree.get_children()
        self.tree.selection_set(first)
        self.tree.focus(second)
        self.tree.focus_force()
        self.root.update()
        self.tree.event_generate("<space>")
        self.root.update()
        self.assertEqual(set(self.tree.selection()), {first, second})

    def test_incremental_refresh_preserves_scroll_and_does_not_reinsert_existing_rows(self):
        self.root.deiconify()
        self.root.geometry("700x250")
        rows = [row(str(index)) for index in range(400)]
        self.tree.sync_items(rows)
        self.root.update()
        self.tree.yview_moveto(0.5)
        self.root.update()
        top = self.tree.get_children()[int(self.tree.yview()[0] * 400)]
        with patch.object(self.tree, "insert", wraps=self.tree.insert) as insert:
            self.tree.sync_items([row("new"), *rows])
        self.assertEqual(insert.call_count, 1)
        self.assertEqual(self.tree.get_children()[int(self.tree.yview()[0] * 401)], top)

    def test_reorder_start_uses_visible_position_for_path_identity(self):
        self.root.deiconify()
        self.tree.sync_items([row("a"), row("b")])
        self.root.update()
        second = self.tree.get_children()[1]
        box = self.tree.bbox(second)
        workflow = SimpleNamespace(_filename_from_tree_item=filename_from_tree_item)
        LibraryWorkflowMixin._start_reorder_drag(workflow, SimpleNamespace(y=box[1] + 1), object(), self.tree)
        self.assertEqual(workflow._reorder_drag["source"], 1)
        self.assertEqual(workflow._reorder_drag["filename"], "b")

    def test_application_theme_refresh_accepts_native_table(self):
        manager = StyleManager(self.root)
        app = SimpleNamespace(
            style_manager=manager,
            _library_panels=[{"tree": self.tree}],
            menu_controller=None,
            _apply_tree_colors=lambda _tree: None,
            _library_ui_controller=lambda: SimpleNamespace(apply_empty_state_colors=lambda _panel: None),
            _refresh_search_placeholder=lambda _panel: None,
        )
        manager.set_theme("dark")
        AppLifecycleMixin._refresh_theme_widgets(app)
        self.assertEqual(ttk.Style(self.root).lookup("Treeview", "background"), manager.get_theme_colors()["surface"])


if __name__ == "__main__":
    unittest.main()
