"""Visible copy, plural selection and formatting contracts."""

import string
import unittest

from app.i18n import TRANSLATIONS, I18n


class I18nTests(unittest.TestCase):
    def test_independent_quantities_use_neutral_labels(self):
        spanish = I18n("es")
        english = I18n("en")
        self.assertIn("Grupos: 1", spanish.t("quality.duplicates", groups=1, tracks=2))
        self.assertIn("Groups: 1", english.t("quality.duplicates", groups=1, tracks=2))
        for key in ("playlist_insert.done", "playlist_prepare.done"):
            self.assertIn("Pistas numeradas: 1", spanish.t(key, tracks=1, renamed=2))
            self.assertIn("Files renamed: 1", english.t(key, tracks=2, renamed=1))

    def test_album_artist_label_has_room_for_translated_text(self):
        import tkinter as tk
        from tkinter import font

        from app.ui.theme import StyleManager
        from app.views.preview_panel import PreviewPanel

        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        StyleManager(root)
        preview = PreviewPanel(root, translator=I18n("es").t, show_inline_editor=False)
        label = preview.field_name_labels["album_artist"]
        root.update_idletasks()
        actual_font = font.Font(root, font=label.cget("font") or "TkDefaultFont")
        self.assertGreaterEqual(label.winfo_reqwidth(), actual_font.measure(label.cget("text")))

    def test_spanish_labels_use_accents_and_consistent_names(self):
        spanish = I18n("es")
        expected = {
            "preview.year": "Año",
            "preview.duration": "Duración",
            "preview.genre": "Género",
            "preview.album_artist": "Artista del álbum",
            "button.add_song": "Agregar canción",
            "menu.language_es": "Español",
            "menu.language_en": "Inglés",
            "menu.invert_selection": "Invertir selección",
            "menu.organization_tools": "Organización",
            "menu.system_diagnostics": "Diagnóstico del sistema",
            "menu.quick_guide": "Guía rápida",
            "menu.playback_history": "Historial de reproducción",
            "metadata_edit.scope_title": "Alcance de la edición",
            "move_position.title": "Posición en la principal",
            "action.song_moved": "Canción movida correctamente.",
        }
        for key, value in expected.items():
            with self.subTest(key=key):
                self.assertEqual(spanish.t(key), value)
                self.assertIn(key, TRANSLATIONS["en"])

    def test_missing_audio_concordance_in_both_languages(self):
        for language, expected in (
            ("es", ("Faltan 0 archivos", "Falta 1 archivo", "Faltan 2 archivos")),
            ("en", ("0 audio files", "1 audio file is", "2 audio files")),
        ):
            for count, fragment in enumerate(expected):
                with self.subTest(language=language, count=count):
                    self.assertIn(fragment, I18n(language).t("audio_editor.project_missing_sources", count=count))

    def test_count_messages_have_bilingual_forms_with_matching_parameters(self):
        formatter = string.Formatter()

        def fields(value):
            return {name for _, name, _, _ in formatter.parse(value) if name}

        for language, catalog in TRANSLATIONS.items():
            for key, text in catalog.items():
                if "{count}" not in text or key.endswith(".one"):
                    continue
                with self.subTest(language=language, key=key):
                    self.assertIn(key + ".one", catalog)
                    self.assertEqual(fields(text), fields(catalog[key + ".one"]))
                    self.assertIn(key + ".one", TRANSLATIONS["en" if language == "es" else "es"])

    def test_plural_translation_keeps_format_values_and_language_switch(self):
        translator = I18n("es")
        self.assertEqual(translator.t("message.updated_files", count=1), "Se actualizó 1 archivo.")
        self.assertEqual(translator.t("message.updated_files", count=2), "Se actualizaron 2 archivos.")
        translator.set_language("en")
        self.assertIn("1 file", translator.t("message.updated_files", count=1))
        self.assertEqual(translator.t("unknown.key"), "unknown.key")


if __name__ == "__main__":
    unittest.main()
