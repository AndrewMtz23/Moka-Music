"""Contracts for the shared visual vocabulary and legacy palettes."""

import ast
import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


class VisualTokenTests(unittest.TestCase):
    def test_system_resolution_preserves_aa_with_detection_and_fallback(self):
        from app.ui.theme import StyleManager

        tokens = self.tokens()
        manager = StyleManager.__new__(StyleManager)
        manager.custom_theme_palettes = {}
        manager.accent_color = ""
        for detected, expected in (("Dark", "dark"), ("Light", "light"), (None, "light")):
            with (
                patch.dict(sys.modules, {"darkdetect": SimpleNamespace(theme=lambda detected=detected: detected)}),
                patch.object(manager, "_apply_theme_colors"),
            ):
                manager.set_theme("system")
            self.assertEqual(manager.current_theme, expected)
            semantic = tokens.theme_tokens(manager.get_theme_colors())
            self.assertGreaterEqual(tokens.contraste(semantic.text_muted, semantic.surface_1), 4.5)
        with patch.dict(sys.modules, {"darkdetect": None}), patch.object(manager, "_apply_theme_colors"):
            manager.set_theme("system")
        self.assertEqual(manager.current_theme, "light")

    def test_direct_player_entrypoint_reaches_application_bootstrap(self):
        player = Path(__file__).resolve().parents[1] / "app/views/player_panel.py"
        script = (
            "import runpy,sys,types; "
            "entry=types.ModuleType('main'); "
            "entry.main=lambda: print('ENTRYPOINT_OK'); "
            "sys.modules['main']=entry; runpy.run_path(sys.argv[1],run_name='__main__')"
        )
        result = subprocess.run(
            [sys.executable, "-I", "-c", script, str(player)], capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ENTRYPOINT_OK", result.stdout)

    def test_wcag_reference_pairs_and_invalid_inputs(self):
        tokens = self.tokens()
        self.assertTrue(hasattr(tokens, "contraste"), "WCAG contrast is missing")
        self.assertEqual(tokens.contraste("#000000", "#FFFFFF"), 21.0)
        self.assertEqual(tokens.contraste("#336699", "#336699"), 1.0)
        self.assertAlmostEqual(tokens.contraste("#777777", "#ffffff"), 4.478, places=3)
        self.assertEqual(tokens.contraste("#fff000", "#123456"), tokens.contraste("#123456", "#fff000"))
        for invalid in (None, "red", "#fff", "#zzzzzz", "123456"):
            with self.subTest(color=invalid), self.assertRaises(ValueError):
                tokens.contraste(invalid, "#ffffff")

    def test_accent_ink_uses_wcag_instead_of_brightness_threshold(self):
        from app.ui.theme import palette_with_accent

        # White on this middle gray falls below AA despite looking 'dark'.
        colors = palette_with_accent({"background": "#ffffff"}, "#888888")
        self.assertEqual(colors["button_text"], "#000000")
        self.assertEqual(colors["highlight_text"], "#000000")

    def test_all_theme_text_roles_meet_aa_on_both_surfaces(self):
        tokens = self.tokens()
        self.assertTrue(hasattr(tokens, "contraste"), "WCAG contrast is missing")
        for name, palette in tokens.THEME_PRESETS.items():
            semantic = tokens.theme_tokens(palette)
            for foreground in (semantic.text, semantic.text_muted):
                for background in (semantic.bg, semantic.surface_1):
                    with self.subTest(theme=name, fg=foreground, bg=background):
                        self.assertGreaterEqual(tokens.contraste(foreground, background), 4.5)

    def test_ink_is_legible_for_dark_light_and_saturated_accents(self):
        tokens = self.tokens()
        self.assertTrue(hasattr(tokens, "tinta_para"), "Contrast-based ink is missing")
        for color in ("#000000", "#ffffff", "#888888", "#ff0000", "#00ff00", "#0000ff", "#ffd400"):
            with self.subTest(color=color):
                self.assertGreaterEqual(tokens.contraste(tokens.tinta_para(color), color), 4.5)

    def test_tokens_import_without_loading_tk_or_application(self):
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys; import app.ui.tokens; assert 'tkinter' not in sys.modules; assert 'app.ui.app' not in sys.modules",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def tokens(self):
        self.assertIsNotNone(importlib.util.find_spec("app.ui.tokens"), "Shared visual tokens are missing")
        from app.ui import tokens

        return tokens

    def test_palette_adapter_exposes_semantic_colors_without_mutating_input(self):
        tokens = self.tokens()
        for palette in tokens.THEME_PRESETS.values():
            original = dict(palette)
            result = tokens.theme_tokens(palette)
            self.assertEqual(result.bg, palette["background"])
            self.assertEqual(result.surface_1, palette["surface"])
            self.assertEqual(result.text_muted, palette["text_secondary"])
            for name in (
                "accent",
                "accent_text",
                "accent_soft",
                "warn_fg",
                "warn_bg",
                "danger_fg",
                "danger_bg",
                "ok_fg",
                "ok_bg",
                "info_fg",
                "info_bg",
            ):
                self.assertRegex(getattr(result, name), r"^#[0-9a-fA-F]{6}$")
            self.assertEqual(palette, original)

    def test_visual_literals_are_centralized(self):
        root = Path(__file__).resolve().parents[1] / "app"
        offenders = []
        for folder in ("ui", "views", "ui_helpers", "controllers", "services"):
            for file in (root / folder).rglob("*.py"):
                if file.name == "tokens.py":
                    continue
                for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                    if (
                        isinstance(node, ast.Constant)
                        and isinstance(node.value, str)
                        and re.fullmatch(r"#[0-9a-fA-F]{6}", node.value)
                    ):
                        offenders.append(f"{file.relative_to(root)}:{node.lineno}")
        self.assertEqual(offenders, [], "UI colors belong to tokens")

    def test_layout_scale_is_available_without_tk_root(self):
        tokens = self.tokens()
        self.assertEqual(tokens.SPACING, (4, 8, 12, 16, 20, 24))
        self.assertEqual(tokens.TYPE_SIZES, (11, 12, 13, 15, 17, 22))
        self.assertEqual(tokens.CONTROL_HEIGHTS["normal"], 36)


if __name__ == "__main__":
    unittest.main()
