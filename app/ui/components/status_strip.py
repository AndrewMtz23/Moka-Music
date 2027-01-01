"""Wrapping status labels with the small text interface used by existing views."""

import tkinter as tk
from tkinter import ttk

from ..tokens import SPACING
from .controls import StatusBadge


def badge_positions(width: int, sizes: list[tuple[int, int]], gap: int) -> tuple[list[tuple[int, int]], int]:
    """Lay out bounded badge sizes independently on each line."""
    x, y, line_height = 0, 0, 0
    points = []
    for item_width, item_height in sizes:
        if x and x + item_width > width:
            x, y, line_height = 0, y + line_height + gap, 0
        points.append((x, y))
        x += item_width + gap
        line_height = max(line_height, item_height)
    return points, y + line_height + gap if sizes else 1


class StatusStrip(ttk.Frame):  # pylint: disable=too-many-ancestors
    """Keep each status readable when a narrow panel needs another line."""

    def __init__(self, parent: tk.Misc, *, text: str = "", kind: str = "neutral", **kwargs) -> None:
        kwargs.pop("wraplength", None)
        super().__init__(parent, **kwargs)
        self.kind = kind
        self._text = ""
        self.badges: list[StatusBadge] = []
        self.bind("<Configure>", self._layout, add="+")
        self.configure(text=text)

    def cget(self, key: str):
        """Expose aggregate text for accessibility descriptions and callers."""
        return self._text if key == "text" else super().cget(key)

    def configure(self, cnf=None, **kwargs):
        """Accept text and wraplength while delegating native frame options."""
        options = dict(cnf or {})
        options.update(kwargs)
        options.pop("wraplength", None)
        text = options.pop("text", None)
        if options:
            super().configure(**options)
        if text is not None and str(text) != self._text:
            self._text = str(text)
            for badge in self.badges:
                badge.destroy()
            self.badges = [
                StatusBadge(self, text=part.strip(), kind=self.kind) for part in self._text.split("·") if part.strip()
            ]
            self._layout()

    def set_kind(self, kind: str) -> None:
        """Update semantic color without changing the available text."""
        self.kind = kind
        for badge in self.badges:
            badge.kind = kind
            badge.refresh_theme()

    def _layout(self, _event=None) -> None:
        width = max(1, self.winfo_width())
        sizes = []
        for badge in self.badges:
            badge.configure(wraplength=max(1, width - 2 * SPACING[1] - SPACING[0]))
            sizes.append((min(width, badge.winfo_reqwidth()), badge.winfo_reqheight()))
        points, height = badge_positions(width, sizes, SPACING[0])
        for badge, (x, y), (item_width, item_height) in zip(self.badges, points, sizes, strict=True):
            badge.place(x=x, y=y, width=item_width, height=item_height)
        super().configure(height=height)
