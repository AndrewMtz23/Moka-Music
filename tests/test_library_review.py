"""Review rules approved for the incoming library."""

import unittest
from unittest.mock import Mock

from app.controllers.metadata_controller import MetadataController
from app.i18n import I18n
from app.models import FilterMode, SortMode, TrackInfo
from app.services.library_review_service import calculate_states, irregular_name, review_summary
from app.services.library_service import sort_files
from app.ui.app_lifecycle import AppLifecycleMixin
from app.ui.library_workflow import LibraryWorkflowMixin


class LibraryReviewTests(unittest.TestCase):
    def test_repeated_number_artist_prefix_only(self):
        for name in ("349 - Animes - 344 - Animes - Song.mp3", "1 - ARTIST - 2 - artist - Song.flac"):
            self.assertTrue(irregular_name(name), name)
        for name in ("Song.mp3", "1 - Artist - Song.mp3", "1 - Artist - 2 - Other - Song.mp3", "Artist - Artist.mp3"):
            self.assertFalse(irregular_name(name), name)

    def test_overlapping_states_and_summary(self):
        states = calculate_states(
            "1 - A - 2 - A - Song.mp3", ["duplicate", "missing_year", "missing_album", "missing_cover"]
        )
        self.assertEqual(states, ("duplicate", "metadata", "irregular_name", "missing_cover"))
        clean = calculate_states("Song.mp3", [])
        self.assertEqual(clean, ("ready",))
        self.assertEqual(
            review_summary([states, clean]),
            {"duplicate": 1, "metadata": 1, "irregular_name": 1, "missing_cover": 1, "ready": 1},
        )

    def test_controller_filters_share_review_snapshot_and_cached_duplicates(self):
        controller = MetadataController()
        controller.carpeta = "C:/fixture"
        controller.archivos = ["1 - A - 2 - A - Song.mp3", "Fine.mp3", "Missing.mp3"]
        controller.duplicate_filenames = Mock(return_value=set())
        controller._issue_cache = {controller.archivos[0]: [], "Fine.mp3": [], "Missing.mp3": ["missing_year"]}
        snapshot = controller.review_snapshot()
        for mode, key in ((FilterMode.IRREGULAR_NAME, "irregular_name"), (FilterMode.METADATA_REVIEW, "metadata")):
            self.assertEqual(
                controller.filter_files(mode=mode), [name for name, states in snapshot.items() if key in states]
            )
        self.assertEqual(
            controller.filter_files(mode=FilterMode.WITH_WARNINGS), [controller.archivos[0], "Missing.mp3"]
        )
        self.assertEqual(controller.filter_files("Missing", FilterMode.WITH_WARNINGS), ["Missing.mp3"])

    def test_title_sort_uses_metadata_and_date_keeps_mtime(self):
        files = ["a.mp3", "z.mp3"]
        cache = {
            name: TrackInfo(name, name, {"title": title}, 0, None, {})
            for name, title in zip(files, ["Zulu", "Alpha"], strict=True)
        }
        self.assertEqual(sort_files(files, cache, SortMode.TITLE, lambda _: 0), list(reversed(files)))
        self.assertEqual(
            sort_files(files, cache, SortMode.DATE_ADDED, lambda name: {"a.mp3": 2, "z.mp3": 1}[name]),
            list(reversed(files)),
        )
        for language, label in (("es", "Fecha de modificación"), ("en", "Date modified")):
            self.assertEqual(I18n(language).t("sort.by_date"), label)

    def test_sort_selection_reaches_controller(self):
        app = Mock()
        app._sort_mode_from_text.return_value = SortMode.ARTIST
        controller = Mock()
        LibraryWorkflowMixin._sort_files(app, controller, "tree", "artist")
        controller.set_sort_mode.assert_called_once_with(SortMode.ARTIST)
        app._set_sort_widget_for_controller.assert_called_once_with(controller, SortMode.ARTIST)

    def test_new_options_round_trip_in_both_languages(self):
        for language in ("es", "en"):
            app = AppLifecycleMixin()
            app.t = I18n(language).t
            for mode in (FilterMode.WITH_WARNINGS, FilterMode.IRREGULAR_NAME, FilterMode.METADATA_REVIEW):
                text = app._filter_text_for_mode(mode)
                self.assertIn(text, app._filter_options())
                self.assertEqual(app._filter_mode_from_text(text), mode)
            self.assertEqual(app._sort_mode_from_text(app._sort_text_for_mode(SortMode.TITLE)), SortMode.TITLE)

    def test_zero_track_number_is_complete_metadata(self):
        controller = MetadataController()
        controller.carpeta = "C:/fixture"
        controller.archivos = ["Song.mp3"]
        controller._metadata_cache = {
            "Song.mp3": TrackInfo(
                "Song.mp3",
                "C:/fixture/Song.mp3",
                {"artist": "A", "album": "B", "year": "2026", "track_number": 0},
                0,
                None,
                {},
            )
        }
        controller._cover_cache = {"Song.mp3": True}
        self.assertEqual(controller.review_snapshot()["Song.mp3"], ("ready",))

    def test_refresh_preserves_selected_sort(self):
        app = Mock()
        app._get_library_panel.return_value = None
        controller = Mock(archivos=[])
        app._library_ui_controller.return_value.refresh_library_tree.return_value = []
        LibraryWorkflowMixin._refresh_library_tree(app, controller, "tree")
        controller.set_sort_mode.assert_not_called()
