import logging
import tkinter as tk
from tkinter import ttk
from typing import Dict

from app.ui.tokens import BLACK, WHITE

from ..utils.window_chrome import theme_application_captions
from .tokens import (
    BASE_FONT_PT,
    BASE_PADDING,
    BASE_ROW_HEIGHT,
    FONT_HEADING,
    FONT_UI,
    SMALL_FONT_PT,
    THEME_PRESETS,
    tinta_para,
)
from .tokens import DARK_PALETTE as DARK_PALETTE
from .tokens import LIGHT_PALETTE as LIGHT_PALETTE

ThemeMode = str
DensityMode = str

DENSITY_SETTINGS = {
    "compact": {"pad": 0.78, "row": 0.82},
    "normal": {"pad": 1.0, "row": 1.0},
    "comfortable": {"pad": 1.18, "row": 1.18},
}


def is_valid_hex_color(color: str) -> bool:
    if not isinstance(color, str):
        return False
    if len(color) != 7 or not color.startswith("#"):
        return False
    return all(character in "0123456789abcdefABCDEF" for character in color[1:])


def readable_text_color(background: str) -> str:
    """Keep the legacy invalid-color fallback, otherwise choose WCAG ink."""
    if not is_valid_hex_color(background):
        return WHITE
    return tinta_para(background)


def palette_with_accent(palette: dict[str, str], accent_color: str) -> dict[str, str]:
    next_palette = dict(palette)
    if not is_valid_hex_color(accent_color):
        return next_palette
    text_color = readable_text_color(accent_color)
    next_palette["primary"] = accent_color
    next_palette["primary_hover"] = accent_color
    next_palette["highlight"] = accent_color
    next_palette["button_text"] = text_color
    next_palette["highlight_text"] = text_color
    return next_palette


class StyleManager:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.style = ttk.Style()
        self.logger = logging.getLogger(__name__)
        self.current_theme: ThemeMode = "light"
        self.current_palette: dict[str, str] = dict(THEME_PRESETS["light"])
        self.custom_theme_palettes: dict[str, dict[str, str]] = {}
        self.font_scale = 1.0
        self.density: DensityMode = "normal"
        self.accent_color = ""
        self.scaling_factor = self._detect_scaling()
        self._setup_base_theme()
        self._create_theme_styles()
        self.set_theme("light")

    def _detect_scaling(self) -> float:
        try:
            from ctypes import windll

            windll.shcore.SetProcessDpiAwareness(1)
            return self.root.winfo_fpixels("1i") / 72.0
        except Exception:
            return 1.0

    def _setup_base_theme(self) -> None:
        self.style.theme_use("clam")
        font_size = max(9, int(BASE_FONT_PT * self.scaling_factor * self.font_scale))
        small_size = max(8, int(SMALL_FONT_PT * self.scaling_factor * self.font_scale))
        self.base_font = (FONT_UI, font_size)
        self.small_font = (FONT_UI, small_size)
        self.heading_font = (FONT_HEADING, font_size)
        self.title_font = (FONT_HEADING, font_size + 1)

        self.root.option_add("*Font", self.base_font)
        self.root.option_add("*Menu.Font", self.small_font)
        self.root.option_add("*Menu.borderWidth", 0)
        self.root.option_add("*Menu.relief", "flat")

    def _create_theme_styles(self) -> None:
        self.light_palette = dict(THEME_PRESETS["light"])
        self.dark_palette = dict(THEME_PRESETS["dark"])
        self._create_common_styles()

    def _create_common_styles(self) -> None:
        density = DENSITY_SETTINGS.get(self.density, DENSITY_SETTINGS["normal"])
        pad_multiplier = density["pad"]
        row_multiplier = density["row"]
        pad_x = int(BASE_PADDING[0] * self.scaling_factor * pad_multiplier)
        pad_y = int(BASE_PADDING[1] * self.scaling_factor * pad_multiplier)
        row_height = int(BASE_ROW_HEIGHT * self.scaling_factor * row_multiplier * self.font_scale)

        self.style.configure("TFrame", background=self._get_color("surface"))
        self.style.configure("Panel.TFrame", background=self._get_color("surface"))
        self.style.configure("TPanedwindow", background=self._get_color("background"))
        for separator in ("Horizontal.TSeparator", "Vertical.TSeparator"):
            self.style.configure(separator, background=self._get_color("border_soft"))
        self.style.configure(
            "TNotebook", background=self._get_color("background"), bordercolor=self._get_color("border")
        )
        self.style.configure(
            "TNotebook.Tab", background=self._get_color("surface_alt"), foreground=self._get_color("text")
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", self._get_color("surface")), ("active", self._get_color("secondary_hover"))],
            foreground=[("selected", self._get_color("text")), ("active", self._get_color("text"))],
        )
        self.style.configure(
            "TSpinbox",
            fieldbackground=self._get_color("field"),
            background=self._get_color("field"),
            foreground=self._get_color("text"),
            arrowcolor=self._get_color("text_secondary"),
            bordercolor=self._get_color("border"),
            insertcolor=self._get_color("text"),
        )
        self.style.map(
            "TSpinbox",
            fieldbackground=[("readonly", self._get_color("field"))],
            foreground=[("disabled", self._get_color("disabled"))],
        )

        self.style.configure(
            "TLabel",
            font=self.base_font,
            foreground=self._get_color("text"),
            background=self._get_color("surface"),
            padding=(2, 2),
        )
        self.style.configure(
            "Muted.TLabel",
            font=self.small_font,
            foreground=self._get_color("text_secondary"),
            background=self._get_color("surface"),
        )
        self.style.configure(
            "Title.TLabel",
            font=self.title_font,
            foreground=self._get_color("text"),
            background=self._get_color("surface"),
        )

        self.style.configure(
            "TLabelframe",
            background=self._get_color("surface"),
            bordercolor=self._get_color("border"),
            darkcolor=self._get_color("border"),
            lightcolor=self._get_color("border"),
            relief="solid",
            borderwidth=1,
            padding=(12, 10),
        )
        self.style.configure(
            "TLabelframe.Label",
            font=self.heading_font,
            foreground=self._get_color("text_secondary"),
            background=self._get_color("surface"),
            padding=(6, 0),
        )

        self.style.configure(
            "TButton",
            font=self.heading_font,
            foreground=self._get_color("button_text"),
            background=self._get_color("primary"),
            borderwidth=0,
            focusthickness=0,
            focuscolor=self._get_color("primary"),
            relief="flat",
            padding=(pad_x + 4, pad_y),
        )
        self.style.map(
            "TButton",
            background=[
                ("disabled", self._get_color("secondary")),
                ("pressed", self._get_color("primary_hover")),
                ("active", self._get_color("primary_hover")),
            ],
            foreground=[
                ("disabled", self._get_color("disabled")),
                ("!disabled", self._get_color("button_text")),
            ],
            relief=[("pressed", "flat"), ("!pressed", "flat")],
        )

        self.style.configure(
            "Secondary.TButton",
            font=self.heading_font,
            foreground=self._get_color("secondary_text"),
            background=self._get_color("secondary"),
            borderwidth=0,
            relief="flat",
            padding=(pad_x + 4, pad_y),
        )
        self.style.map(
            "Secondary.TButton",
            background=[
                ("active", self._get_color("secondary_hover")),
                ("pressed", self._get_color("secondary_hover")),
            ],
            foreground=[("!disabled", self._get_color("secondary_text"))],
        )

        self.style.configure(
            "Accent.TButton",
            font=self.heading_font,
            foreground=self._get_color("button_text"),
            background=self._get_color("primary"),
            borderwidth=0,
            relief="flat",
            padding=(pad_x + 4, pad_y),
        )
        self.style.map(
            "Accent.TButton",
            background=[("active", self._get_color("primary_hover")), ("pressed", self._get_color("primary_hover"))],
            foreground=[("!disabled", self._get_color("button_text"))],
        )

        self.style.configure(
            "TEntry",
            font=self.base_font,
            foreground=self._get_color("text"),
            background=self._get_color("field"),
            fieldbackground=self._get_color("field"),
            insertcolor=self._get_color("text"),
            bordercolor=self._get_color("border"),
            lightcolor=self._get_color("border"),
            darkcolor=self._get_color("border"),
            borderwidth=1,
            relief="solid",
            padding=(pad_x, pad_y),
        )
        self.style.map(
            "TEntry",
            bordercolor=[("focus", self._get_color("primary")), ("!focus", self._get_color("border"))],
        )

        self.style.configure(
            "TCombobox",
            font=self.base_font,
            foreground=self._get_color("text"),
            background=self._get_color("field"),
            fieldbackground=self._get_color("field"),
            selectbackground=self._get_color("field"),
            selectforeground=self._get_color("text"),
            bordercolor=self._get_color("border"),
            lightcolor=self._get_color("border"),
            darkcolor=self._get_color("border"),
            arrowcolor=self._get_color("text_secondary"),
            relief="solid",
            padding=(pad_x, pad_y),
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", self._get_color("field"))],
            foreground=[("readonly", self._get_color("text"))],
            bordercolor=[("focus", self._get_color("primary")), ("!focus", self._get_color("border"))],
        )

        self.style.configure(
            "TCheckbutton",
            font=self.base_font,
            foreground=self._get_color("text"),
            background=self._get_color("surface"),
            indicatorcolor=self._get_color("field"),
            bordercolor=self._get_color("border"),
            padding=(6, 2),
        )
        self.style.map(
            "TCheckbutton",
            foreground=[("disabled", self._get_color("disabled")), ("!disabled", self._get_color("text"))],
            background=[("active", self._get_color("surface"))],
            indicatorcolor=[
                ("selected", self._get_color("primary")),
                ("!selected", self._get_color("field")),
            ],
        )

        self.style.configure(
            "Treeview",
            font=self.base_font,
            foreground=self._get_color("text"),
            background=self._get_color("surface"),
            fieldbackground=self._get_color("surface"),
            bordercolor=self._get_color("border_soft"),
            borderwidth=0,
            rowheight=row_height,
        )
        self.style.configure(
            "Treeview.Heading",
            font=self.heading_font,
            foreground=self._get_color("text_secondary"),
            background=self._get_color("surface_alt"),
            bordercolor=self._get_color("border_soft"),
            relief="flat",
            padding=(8, 8),
        )
        self.style.map(
            "Treeview",
            background=[("selected", self._get_color("highlight"))],
            foreground=[("selected", self._get_color("highlight_text"))],
        )
        self.style.map(
            "Treeview.Heading",
            background=[("active", self._get_color("surface_alt"))],
            foreground=[("active", self._get_color("text"))],
        )

        self.style.configure(
            "Vertical.TScrollbar",
            gripcount=0,
            background=self._get_color("surface_alt"),
            troughcolor=self._get_color("surface"),
            bordercolor=self._get_color("surface"),
            arrowcolor=self._get_color("text_secondary"),
            relief="flat",
            width=12,
        )
        self.style.configure(
            "Horizontal.TScrollbar",
            gripcount=0,
            background=self._get_color("surface_alt"),
            troughcolor=self._get_color("surface"),
            bordercolor=self._get_color("surface"),
            arrowcolor=self._get_color("text_secondary"),
            relief="flat",
            width=12,
        )

        self.style.configure(
            "Horizontal.TProgressbar",
            background=self._get_color("primary"),
            troughcolor=self._get_color("surface_alt"),
            bordercolor=self._get_color("surface_alt"),
            lightcolor=self._get_color("primary"),
            darkcolor=self._get_color("primary"),
            thickness=int(8 * self.scaling_factor),
        )
        for scrollbar in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
            self.style.map(
                scrollbar,
                background=[("pressed", self._get_color("primary")), ("active", self._get_color("secondary_hover"))],
                arrowcolor=[("disabled", self._get_color("disabled")), ("active", self._get_color("text"))],
            )

        self.style.configure(
            "Horizontal.TScale",
            background=self._get_color("surface"),
            troughcolor=self._get_color("surface_alt"),
            bordercolor=self._get_color("border"),
            lightcolor=self._get_color("primary"),
            darkcolor=self._get_color("primary"),
        )

        self.style.configure("Success.TLabel", foreground=self._get_color("success"))
        self.style.configure("Error.TLabel", foreground=self._get_color("error"))
        self.style.configure("Warning.TLabel", foreground=self._get_color("warning"))

    def _get_color(self, color_name: str) -> str:
        return self.current_palette.get(color_name, BLACK)

    def set_theme(self, theme: ThemeMode) -> None:
        if theme == "system":
            try:
                import darkdetect

                detected = darkdetect.theme()
                theme = "dark" if detected and detected.lower() == "dark" else "light"
            except Exception:
                theme = "light"

        palette = self.custom_theme_palettes.get(theme)
        if palette is None and theme not in THEME_PRESETS:
            theme = "light"
            palette = THEME_PRESETS[theme]
        elif palette is None:
            palette = THEME_PRESETS[theme]

        self.current_theme = theme
        self.current_palette = palette_with_accent(palette, self.accent_color)
        self._apply_theme_colors()

    def set_custom_themes(self, custom_themes: list[dict[str, object]]) -> None:
        palettes: dict[str, dict[str, str]] = {}
        for theme in custom_themes:
            theme_id = str(theme.get("id", "") or "")
            base_theme = str(theme.get("base_theme", "light") or "light")
            if not theme_id:
                continue
            base_palette = THEME_PRESETS.get(base_theme, THEME_PRESETS["light"])
            accent_color = str(theme.get("accent_color", "") or "")
            palettes[theme_id] = palette_with_accent(base_palette, accent_color)
        self.custom_theme_palettes = palettes

    def set_appearance_options(
        self,
        *,
        font_scale: float | None = None,
        density: DensityMode | None = None,
        accent_color: str | None = None,
    ) -> None:
        if font_scale is not None:
            self.font_scale = max(0.85, min(1.3, float(font_scale)))
        if density is not None:
            self.density = density if density in DENSITY_SETTINGS else "normal"
        if accent_color is not None:
            self.accent_color = accent_color.lower() if is_valid_hex_color(accent_color) else ""
            base_palette = self.custom_theme_palettes.get(
                self.current_theme, THEME_PRESETS.get(self.current_theme, THEME_PRESETS["light"])
            )
            self.current_palette = palette_with_accent(base_palette, self.accent_color)
        self._setup_base_theme()
        self._apply_theme_colors()

    def _apply_theme_colors(self) -> None:
        self.root.configure(bg=self._get_color("background"))
        theme_application_captions(self.root, self.current_palette)
        self.root.option_add("*Menu.background", self._get_color("surface"))
        self.root.option_add("*Menu.foreground", self._get_color("text"))
        self.root.option_add("*Menu.activeBackground", self._get_color("primary"))
        self.root.option_add("*Menu.activeForeground", self._get_color("button_text"))
        self.root.option_add("*Menu.disabledForeground", self._get_color("disabled"))
        self.root.option_add("*Menu.selectColor", self._get_color("primary"))
        self._create_common_styles()

        popup_colors = {
            "background": self._get_color("field"),
            "foreground": self._get_color("text"),
            "selectBackground": self._get_color("highlight"),
            "selectForeground": self._get_color("highlight_text"),
        }
        for option, value in popup_colors.items():
            self.root.option_add(f"*TCombobox*Listbox.{option}", value)
        # Popdowns are native Tcl widgets: option_add only affects future ones.
        pending = [str(self.root)]
        while pending:
            path = pending.pop()
            if self.root.tk.call("winfo", "class", path) == "TCombobox":
                listbox = f"{path}.popdown.f.l"
                if self.root.tk.call("winfo", "exists", listbox):
                    options = [part for key, value in popup_colors.items() for part in (f"-{key.lower()}", value)]
                    self.root.tk.call(listbox, "configure", *options)
            pending.extend(self.root.tk.splitlist(self.root.tk.call("winfo", "children", path)))

        from .components.base import refresh_components

        refresh_components(self.root, self.current_palette)

    def adjust_for_dpi(self) -> None:
        self._setup_base_theme()
        self._create_common_styles()

    def get_theme_colors(self) -> Dict[str, str]:
        return self.current_palette

    def create_rounded_style(self, widget_type: str, radius: int = 10):
        return f"Rounded.{widget_type}"
