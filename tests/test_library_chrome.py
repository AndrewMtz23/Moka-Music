"""Native review controls preserve actions and share table state."""

import tkinter as tk
import unittest
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock

from app.controllers.metadata_controller import MetadataController
from app.i18n import I18n
from app.models import FilterMode
from app.ui.tokens import DARK_PALETTE
from app.views.library_panel import build_library_panel


class LibraryChromeTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.controller = MetadataController()
        self.controller.carpeta = "C:/Music/Incoming"
        self.controller.archivos = ["1 - A - 2 - A - Song.mp3", "Fine.mp3"]
        self.controller._issue_cache = {self.controller.archivos[0]: ["missing_year"], "Fine.mp3": []}
        self.controller.duplicate_filenames = Mock(return_value=set())
        self.callbacks = {
            name: Mock()
            for name in (
                "on_select_folder",
                "on_song_select",
                "on_play_selected",
                "on_start_reorder",
                "on_finish_reorder",
                "on_context_menu",
                "on_sort",
                "on_refresh",
                "on_action",
                "on_clear_folder",
                "on_refresh_folder",
                "on_delete_selected",
            )
        }
        self.bundle = build_library_panel(
            ttk.Panedwindow(self.root),
            controller=self.controller,
            title="Entrante",
            is_main=False,
            t=I18n("es").t,
            style_manager=SimpleNamespace(get_theme_colors=lambda: DARK_PALETTE, base_font=("Segoe UI", 10)),
            sort_options=[],
            filter_options=[],
            **self.callbacks,
        )
        self.chrome = self.bundle.chrome
        self.bundle.tree.sync_items(
            [
                {"text": name, "values": (index, "C:/Music/Incoming/" + name, name, "A", ""), "tags": (name,)}
                for index, name in enumerate(self.controller.archivos)
            ]
        )

    def test_summary_counts_match_filter_and_change_filter_without_losing_search(self):
        self.bundle.search_var.set("Song")
        self.chrome.refresh(I18n("es").t)
        self.assertIn("1", self.chrome.summary_buttons["metadata"].cget("text"))
        self.chrome.summary_buttons["metadata"].invoke()
        self.assertEqual(self.bundle.filter_var.get(), "Datos por revisar")
        self.assertEqual(self.bundle.search_var.get(), "Song")
        self.assertEqual(len(self.controller.filter_files(mode=FilterMode.METADATA_REVIEW)), 1)
        self.assertIn("Incoming", self.bundle.select_button.cget("text"))

    def test_move_is_disabled_for_zero_or_multiple_selection_until_batch_workflow(self):
        self.chrome.refresh(I18n("es").t)
        tree = self.bundle.tree
        self.assertTrue(self.bundle.action_button.instate(["disabled"]))
        tree.selection_set(tree.get_children()[0])
        self.chrome.refresh_selection()
        self.assertFalse(self.bundle.action_button.instate(["disabled"]))
        self.bundle.action_button.invoke()
        self.callbacks["on_action"].assert_called_once()
        tree.selection_set(*tree.get_children())
        self.chrome.refresh_selection()
        self.assertTrue(self.bundle.action_button.instate(["disabled"]))
        self.assertIn("una", self.chrome.selection_label.cget("text"))

    def test_secondary_actions_and_translation_remain_accessible(self):
        self.chrome.refresh(I18n("en").t)
        self.chrome.more_menu.invoke(0)
        self.callbacks["on_clear_folder"].assert_called_once()
        self.chrome.more_menu.invoke(1)
        self.callbacks["on_delete_selected"].assert_called_once()
        self.assertIn("Metadata", self.chrome.summary_buttons["metadata"].cget("text"))
        self.chrome.segment_buttons["duplicates"].invoke()
        self.assertEqual(self.bundle.filter_var.get(), "Duplicates")

    def test_native_selection_event_keeps_checkboxes_in_sync(self):
        tree = self.bundle.tree
        first = tree.get_children()[0]
        tree.selection_set(first)
        self.root.update()
        self.assertEqual(tree.set(first, "checked"), "☑")
        tree.selection_remove(first)
        self.root.update()
        self.assertEqual(tree.set(first, "checked"), "☐")
