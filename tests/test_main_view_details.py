"""Quality, playback status and native wrapping badges."""

import tkinter as tk
import unittest

from app.i18n import I18n
from app.services.track_presentation_service import metadata_complete, quality_labels
from app.ui.components.status_strip import StatusStrip, badge_positions


class MainViewDetailsTests(unittest.TestCase):
    def test_quality_labels_use_real_quality_schema_and_both_languages(self):
        quality = {
            "format": "MP3",
            "bitrate_kbps": 320,
            "sample_rate": 44100,
            "channels": "stereo",
            "file_size_mb": 5.7,
        }
        self.assertEqual(quality_labels(quality, I18n("es").t), ["MP3", "320 kbps", "44.1 kHz", "Estéreo", "5.7 MB"])
        self.assertEqual(quality_labels(quality, I18n("en").t)[3], "Stereo")
        self.assertEqual(quality_labels({}, I18n("es").t), [])
        self.assertEqual(quality_labels({"possibly_corrupt": True}, I18n("en").t), ["Possibly corrupt"])

    def test_zero_track_is_complete_but_invalid_or_missing_fields_are_not(self):
        metadata = {"title": "Song", "artist": "A", "album": "B", "year": "2026", "track_number": 0}
        self.assertTrue(metadata_complete(metadata))
        for value in (None, "", -1, "invalid"):
            self.assertFalse(metadata_complete({**metadata, "track_number": value}))
        self.assertFalse(metadata_complete({**metadata, "artist": " "}))

    def test_badge_positions_do_not_share_column_widths_across_rows(self):
        points, height = badge_positions(240, [(140, 20), (70, 20), (100, 20), (130, 20)], 4)
        self.assertEqual(points, [(0, 0), (144, 0), (0, 24), (104, 24)])
        self.assertEqual(height, 48)

    def test_badges_wrap_without_losing_status_text_and_can_clear(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.geometry("240x220+10000+10000")
        strip = StatusStrip(root, text="MP3 · 320 kbps · 44.1 kHz · Estéreo · 5.7 MB")
        strip.pack(fill="x")
        root.update()
        self.assertEqual(len(strip.badges), 5)
        self.assertGreater(strip.badges[-1].winfo_y(), strip.badges[0].winfo_y())
        for badge in strip.badges:
            self.assertLessEqual(badge.winfo_x() + badge.winfo_width(), strip.winfo_width())
        strip.configure(text="")
        self.assertEqual(strip.cget("text"), "")
        self.assertEqual(strip.badges, [])
