"""Small theme subscription shared by native components."""

import tkinter as tk
from weakref import WeakSet

from ..tokens import LIGHT_PALETTE


def _subscribers(root: tk.Misc) -> WeakSet:
    """Keep subscriptions on the Tk interpreter, including standalone previews."""
    if not hasattr(root, "component_subscribers"):
        root.component_subscribers = WeakSet()
    return root.component_subscribers


def focused_widget(root: tk.Misc) -> tk.Misc | None:
    """Native Tcl popdowns have no Python widget; treat them as external focus."""
    try:
        return root.focus_get()
    except KeyError:
        return None


class ThemedComponent(tk.Misc):
    """Refresh live components without application-level imports or global binds."""

    def watch_theme(self) -> None:
        """Register weakly with the interpreter's root and apply its palette."""
        root = self._root()
        _subscribers(root).add(self)
        self.refresh_theme()

    @property
    def palette(self) -> dict[str, str]:
        """Read the active palette, including compatible defaults."""
        return {**LIGHT_PALETTE, **getattr(self._root(), "component_palette", {})}

    def refresh_theme(self) -> None:
        """Subclasses paint their native widgets."""
        raise NotImplementedError


def refresh_components(root: tk.Misc, palette: dict[str, str]) -> None:
    """Publish a palette after ttk styles have been updated."""
    root.component_palette = dict(palette)
    for component in tuple(getattr(root, "component_subscribers", ())):
        if component.winfo_exists():
            component.refresh_theme()
        else:
            root.component_subscribers.discard(component)
