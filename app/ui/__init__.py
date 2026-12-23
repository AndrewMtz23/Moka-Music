"""Lazy UI exports so pure tokens can be used without loading the application."""

from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .app import MokaMusicApp, iniciar_app
    from .theme import StyleManager, ThemeMode

__all__ = ["MokaMusicApp", "StyleManager", "ThemeMode", "iniciar_app"]


def __getattr__(name: str) -> Any:
    """Preserve public imports while avoiding controller/view import cycles."""
    if name in ("MokaMusicApp", "iniciar_app"):
        return getattr(import_module(".app", __name__), name)
    if name in ("StyleManager", "ThemeMode"):
        return getattr(import_module(".theme", __name__), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
