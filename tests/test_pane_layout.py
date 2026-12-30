"""Library and preview proportions stay usable after resizing."""

import tkinter as tk
import unittest
from tkinter import ttk

from app.ui_helpers.pane_layout import keep_proportions


class PaneLayoutTests(unittest.TestCase):
    def test_resize_preserves_default_and_user_adjusted_split(self):
        root = tk.Tk()
        root.attributes("-alpha", 0)
        self.addCleanup(root.destroy)
        panes = ttk.Panedwindow(root, orient="horizontal")
        panes.pack(fill="both", expand=True)
        panes.add(ttk.Frame(panes))
        panes.add(ttk.Frame(panes))
        keep_proportions(panes, horizontal=True, initial_ratio=0.6)
        root.geometry("1000x400")
        root.update()
        self.assertAlmostEqual(panes.sashpos(0), 600, delta=2)
        panes.sashpos(0, 400)
        panes.event_generate("<ButtonRelease-1>")
        root.geometry("1200x400")
        root.update()
        self.assertAlmostEqual(panes.sashpos(0), 480, delta=2)


if __name__ == "__main__":
    unittest.main()
