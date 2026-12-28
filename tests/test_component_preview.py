"""The developer gallery remains usable with larger Tk font scaling."""

import tkinter as tk
import unittest


class ComponentPreviewTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.attributes("-alpha", 0)
        self.addCleanup(self.root.destroy)

    def test_preview_can_scroll_all_controls_at_large_scale(self):
        from tools.preview_components import ComponentPreview

        original = self.root.tk.call("tk", "scaling")
        self.addCleanup(self.root.tk.call, "tk", "scaling", original)
        self.root.tk.call("tk", "scaling", 2.0)
        self.root.geometry("1100x650")
        preview = ComponentPreview(self.root, language="en")
        preview.set_theme("light")
        self.assertEqual(preview.theme_picker.get(), "Light / white")
        self.root.update()
        self.assertTrue(hasattr(preview, "canvas"), "The gallery needs a scrollable viewport at large DPI")
        preview.canvas.yview_moveto(1)
        self.root.update()
        self.assertGreater(preview.canvas.yview()[0], 0)
        self.assertAlmostEqual(preview.canvas.yview()[1], 1, places=2)
