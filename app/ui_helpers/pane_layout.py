"""Keep native sash positions proportional without overriding manual resizing."""

from tkinter import Event, ttk


def sash_position(extent: int, ratio: float) -> int:
    """Compute a bounded position from a stored relative split."""
    return max(0, min(extent, round(extent * ratio)))


def keep_proportions(panes: ttk.Panedwindow, *, horizontal: bool, initial_ratio: float) -> None:
    """Retain user sash adjustments across owner size changes."""
    ratio = initial_ratio
    previous_extent = 0

    def resize(event: Event) -> None:
        nonlocal previous_extent
        extent = event.width if horizontal else event.height
        if event.widget is panes and extent != previous_extent:
            previous_extent = extent
            panes.sashpos(0, sash_position(extent, ratio))

    def remember(_event: Event) -> None:
        nonlocal ratio
        extent = panes.winfo_width() if horizontal else panes.winfo_height()
        if extent > 1:
            ratio = panes.sashpos(0) / extent

    panes.bind("<Configure>", resize, add="+")
    panes.bind("<ButtonRelease-1>", remember, add="+")
