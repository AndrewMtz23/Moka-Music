"""Shared visual values, independent of Tk and application initialization."""

from dataclasses import dataclass
from typing import Mapping

FONT_UI = "Segoe UI"
FONT_HEADING = "Segoe UI Semibold"
FONT_MONO = "Consolas"
FONT_UI_FALLBACK = "Inter"
FONT_MONO_PREFERRED = "Cascadia Mono"
TYPE_SIZES = (11, 12, 13, 15, 17, 22)
SPACING = (4, 8, 12, 16, 20, 24)
RADII = {"control": 6, "card": 8, "panel": 10, "dialog": 12}
CONTROL_HEIGHTS = {"compact": 32, "normal": 36, "transport": 44}
COMPONENT_BORDER = 1
FOCUS_BORDER = 2
COMPONENT_WRAP = 360
DIALOG_SIZE = (640, 480)
TOAST_WIDTH = 400
PREVIEW_SIZE = (1100, 820)
LIBRARY_COLUMNS = {"checked": 32, "num": 44, "title": 220, "artist": 120, "status": 170}
PREVIEW_COVER_SIZE = 148
# Legacy geometry is retained until each screen's redesign.
BASE_FONT_PT = 10
SMALL_FONT_PT = 9
BASE_ROW_HEIGHT = 30
BASE_PADDING = (10, 7)

LIGHT_PALETTE = {
    "background": "#f6f6f4",
    "surface": "#ffffff",
    "surface_alt": "#eeeeeb",
    "field": "#ffffff",
    "primary": "#111111",
    "primary_hover": "#2a2a2a",
    "secondary": "#ededeb",
    "secondary_hover": "#dededb",
    "button_text": "#ffffff",
    "secondary_text": "#111111",
    "text": "#111111",
    "text_secondary": "#666666",
    "disabled": "#a1a1a1",
    "highlight": "#111111",
    "highlight_text": "#ffffff",
    "error": "#b91c1c",
    "success": "#166534",
    "warning": "#92400e",
    "border": "#d7d7d2",
    "border_soft": "#e7e7e3",
}

DARK_PALETTE = {
    "background": "#0f0f10",
    "surface": "#18181b",
    "surface_alt": "#202124",
    "field": "#111113",
    "primary": "#f5f5f5",
    "primary_hover": "#e5e5e5",
    "secondary": "#2b2c30",
    "secondary_hover": "#3a3b40",
    "button_text": "#0f0f10",
    "secondary_text": "#f5f5f5",
    "text": "#f4f4f5",
    "text_secondary": "#a1a1aa",
    "disabled": "#696970",
    "highlight": "#ffffff",
    "highlight_text": "#111113",
    "error": "#ef4444",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "border": "#303036",
    "border_soft": "#242429",
}

THEME_PRESETS: dict[str, dict[str, str]] = {
    "light": LIGHT_PALETTE,
    "dark": DARK_PALETTE,
    "moka_classic": {
        **LIGHT_PALETTE,
        "background": "#f7f3ec",
        "surface": "#fffaf2",
        "surface_alt": "#efe7da",
        "primary": "#6d3d14",
        "primary_hover": "#87511f",
        "highlight": "#6d3d14",
        "warning": "#a16207",
        "border": "#dfd0bd",
        "border_soft": "#eadfce",
    },
    "midnight_blue": {
        **DARK_PALETTE,
        "background": "#09111f",
        "surface": "#111827",
        "surface_alt": "#1f2937",
        "field": "#0b1220",
        "primary": "#93c5fd",
        "primary_hover": "#bfdbfe",
        "secondary": "#1e3a5f",
        "secondary_hover": "#25476f",
        "button_text": "#08111f",
        "highlight": "#60a5fa",
        "highlight_text": "#06111f",
        "warning": "#fbbf24",
        "border": "#2d405f",
        "border_soft": "#1f314a",
    },
    "forest": {
        **DARK_PALETTE,
        "background": "#0c1510",
        "surface": "#132019",
        "surface_alt": "#1c2d23",
        "field": "#0f1a14",
        "primary": "#86efac",
        "primary_hover": "#bbf7d0",
        "secondary": "#244232",
        "secondary_hover": "#31563f",
        "button_text": "#07120c",
        "highlight": "#4ade80",
        "highlight_text": "#06120b",
        "success": "#22c55e",
        "warning": "#eab308",
        "border": "#294637",
        "border_soft": "#20372b",
    },
    "rose": {
        **LIGHT_PALETTE,
        "background": "#fff1f2",
        "surface": "#fff7f7",
        "surface_alt": "#ffe4e6",
        "field": "#ffffff",
        "primary": "#be123c",
        "primary_hover": "#9f1239",
        "highlight": "#be123c",
        "success": "#15803d",
        "warning": "#b45309",
        "border": "#fecdd3",
        "border_soft": "#ffe4e6",
    },
    "high_contrast": {
        **DARK_PALETTE,
        "background": "#000000",
        "surface": "#000000",
        "surface_alt": "#171717",
        "field": "#050505",
        "primary": "#ffffff",
        "primary_hover": "#facc15",
        "secondary": "#262626",
        "secondary_hover": "#404040",
        "button_text": "#000000",
        "secondary_text": "#ffffff",
        "text": "#ffffff",
        "text_secondary": "#e5e5e5",
        "highlight": "#facc15",
        "highlight_text": "#000000",
        "warning": "#facc15",
        "border": "#ffffff",
        "border_soft": "#737373",
    },
    "oled_black": {
        **DARK_PALETTE,
        "background": "#000000",
        "surface": "#050505",
        "surface_alt": "#101010",
        "field": "#000000",
        "primary": "#e5e7eb",
        "primary_hover": "#ffffff",
        "secondary": "#18181b",
        "secondary_hover": "#27272a",
        "highlight": "#e5e7eb",
        "highlight_text": "#000000",
        "border": "#1f1f23",
        "border_soft": "#151519",
    },
}


# Compatibility colors for existing widgets; migrate to semantic roles per phase.
INK = "#111111"
WHITE = "#ffffff"
BLACK = "#000000"
MUTED_INK = "#666666"
TOOLTIP_BG = "#111318"
TOOLTIP_TEXT = "#f5f7fb"
MENU_SURFACE_ALT = "#eeeeee"
DISABLED_INK = "#a1a1a1"
DIALOG_SURFACE_ALT = "#f3f4f6"
FALLBACK_ACCENT = "#2563eb"
FALLBACK_BG = "#f6f6f4"
DIALOG_BORDER = "#e5e7eb"
FALLBACK_COVER_BG = "#333333"
PLAYER_BG = "#f4f6fb"
PLAYER_SURFACE_ALT = "#f8fafc"
PLAYER_TEXT = "#111827"
PLAYER_MUTED = "#7c8492"
PLAYER_BORDER = "#d7dbe3"
PLAYER_FOOTER_BG = "#0b0d10"
PLAYER_FOOTER_BORDER = "#1f2937"
FALLBACK_SURFACE_ALT = "#eeeeeb"
COMPARISON_NEW = "#1f8f55"
COMPARISON_WARNING = "#b45309"
TOAST_SUCCESS_BG = "#12351f"
TOAST_SUCCESS_TEXT = "#d9ffe5"
TOAST_SUCCESS_BORDER = "#2f8f46"
TOAST_WARNING_BG = "#3b300f"
TOAST_WARNING_TEXT = "#fff2bf"
TOAST_WARNING_BORDER = "#b98a00"
TOAST_ERROR_BG = "#401a1a"
TOAST_ERROR_TEXT = "#ffe0e0"
TOAST_ERROR_BORDER = "#bf4040"
TOAST_INFO_BG = "#17263a"
TOAST_INFO_TEXT = "#e3efff"
TOAST_INFO_BORDER = "#3e78bd"


@dataclass(frozen=True)
class ThemeTokens:
    """Semantic roles shared by the redesigned views."""

    bg: str
    surface_1: str
    surface_2: str
    border: str
    text: str
    text_muted: str
    accent: str
    accent_text: str
    accent_soft: str
    warn_fg: str
    warn_bg: str
    danger_fg: str
    danger_bg: str
    ok_fg: str
    ok_bg: str
    info_fg: str
    info_bg: str


def theme_tokens(palette: Mapping[str, str]) -> ThemeTokens:
    """Adapt legacy/custom palettes without modifying them or their colors."""
    colors = {**LIGHT_PALETTE, **palette}
    return ThemeTokens(
        bg=colors["background"],
        surface_1=colors["surface"],
        surface_2=colors["surface_alt"],
        border=colors["border"],
        text=colors["text"],
        text_muted=colors["text_secondary"],
        accent=colors["primary"],
        accent_text=colors["text"],
        accent_soft=colors["surface_alt"],
        warn_fg=colors["warning"],
        warn_bg=colors["surface"],
        danger_fg=colors["error"],
        danger_bg=colors["surface"],
        ok_fg=colors["success"],
        ok_bg=colors["surface"],
        info_fg=colors["text_secondary"],
        info_bg=colors["surface_alt"],
    )


def contraste(color_a: str, color_b: str) -> float:
    """Return WCAG sRGB contrast for two opaque six-digit RGB colors."""

    def luminance(color: str) -> float:
        if (
            not isinstance(color, str)
            or len(color) != 7
            or not color.startswith("#")
            or any(char not in "0123456789abcdefABCDEF" for char in color[1:])
        ):
            raise ValueError("Expected an opaque #RRGGBB color")
        channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels]
        return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722), strict=True))

    first, second = luminance(color_a), luminance(color_b)
    return (max(first, second) + 0.05) / (min(first, second) + 0.05)


def tinta_para(fondo: str) -> str:
    """Choose black or white by the highest contrast, guaranteeing AA."""
    return BLACK if contraste(BLACK, fondo) >= contraste(WHITE, fondo) else WHITE
