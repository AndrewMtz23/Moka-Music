"""Field shortcuts and coherent durations on the redesigned main view."""

import tkinter as tk
import unittest

from app.controllers.metadata_dialog_controller import METADATA_FIELDS
from app.i18n import I18n
from app.utils.audio_utils import AudioUtils
from app.views.modals.edit_metadata_modal import request_metadata_edit
from app.views.preview_panel import PreviewPanel


class PreviewRedesignTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.preview = PreviewPanel(self.root, translator=I18n("es").t, show_inline_editor=False)

    def test_missing_field_shortcut_targets_only_empty_field(self):
        fields = []
        self.preview.on_edit_field_requested = fields.append
        self.preview.update_preview({"title": "Song", "artist": "Artist", "genre": "", "track_number": 0})
        self.assertEqual(self.preview.info_labels["genre"].cget("text"), "+ Añadir")
        self.preview.info_labels["genre"].invoke()
        self.assertEqual(fields, ["genre"])
        self.assertEqual(self.preview.info_labels["track_number"].cget("text"), "0")
        self.preview.info_labels["track_number"].invoke()
        self.assertEqual(fields, ["genre"])
        self.preview.clear_preview()
        self.preview.info_labels["genre"].invoke()
        self.assertEqual(fields, ["genre"])

    def test_reveal_file_passes_current_path_and_disables_for_empty_preview(self):
        paths = []
        self.preview.on_show_file_requested = paths.append
        self.preview.update_preview({"title": "Song", "file_path": "C:/Music/Song.mp3"})
        self.preview.show_file_button.invoke()
        self.assertEqual(paths, ["C:/Music/Song.mp3"])
        self.preview.clear_preview()
        self.preview.show_file_button.invoke()
        self.assertEqual(paths, ["C:/Music/Song.mp3"])

    def test_preview_and_player_round_total_seconds_including_minute_carry(self):
        for seconds, expected in ((148.7, "02:29"), (59.9, "01:00"), (3599.8, "01:00:00"), (0, "00:00")):
            self.assertEqual(AudioUtils.format_time(seconds), expected)
            self.assertEqual(self.preview._format_duration(seconds), expected)

    def test_metadata_dialog_can_focus_the_requested_empty_field(self):
        self.root.attributes("-alpha", 0)
        self.root.deiconify()
        observed = []

        def inspect():
            modal = next(child for child in self.root.winfo_children() if isinstance(child, tk.Toplevel))
            focus = self.root.focus_get()
            observed.append(focus.get() if focus and focus.winfo_class() == "TEntry" else None)
            modal.destroy()

        self.root.after(200, inspect)
        request_metadata_edit(
            self.root,
            I18n("es").t,
            METADATA_FIELDS,
            {"title": "Title", "genre": "Target"},
            selected_count=1,
            is_batch_edit=False,
            initial_field="genre",
        )
        self.assertEqual(observed, ["Target"])


if __name__ == "__main__":
    unittest.main()
