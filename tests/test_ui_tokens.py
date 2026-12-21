"""Contracts for the shared visual vocabulary and legacy palettes."""

import ast
import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path


class VisualTokenTests(unittest.TestCase):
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
        for folder in ("ui", "views", "ui_helpers", "controllers"):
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
