"""Native, keyboard-operable controls using the shared visual tokens."""

# Native Tk widgets already inherit all three geometry managers and Misc.
# pylint: disable=too-many-ancestors

import tkinter as tk
from collections.abc import Callable, Sequence

from ...i18n import I18n
from ...ui_helpers.widgets import ToolTip
from ..tokens import (
    BASE_FONT_PT,
    COMPONENT_BORDER,
    COMPONENT_WRAP,
    FOCUS_BORDER,
    FONT_HEADING,
    FONT_MONO,
    FONT_UI,
    SPACING,
    contraste,
    tinta_para,
)
from .base import ThemedComponent


class Button(ThemedComponent, tk.Button):
    """Button with an explicit semantic variant and a native accessible caption."""

    def __init__(self, parent: tk.Misc, *, text: str, variant: str = "primary", **kwargs) -> None:
        if variant not in ("primary", "secondary", "ghost", "danger"):
            raise ValueError("Unknown button variant")
        self.variant = variant
        super().__init__(
            parent,
            text=text,
            takefocus=True,
            relief="flat",
            borderwidth=COMPONENT_BORDER,
            highlightthickness=FOCUS_BORDER,
            padx=SPACING[2],
            pady=SPACING[1],
            font=(FONT_UI, BASE_FONT_PT),
            **kwargs,
        )
        self.bind("<FocusIn>", lambda _event: self.refresh_theme(), add="+")
        self.bind("<FocusOut>", lambda _event: self.refresh_theme(), add="+")
        self.watch_theme()

    def refresh_theme(self) -> None:
        colors = self.palette
        backgrounds = {"primary": "primary", "secondary": "secondary", "ghost": "surface", "danger": "error"}
        background = colors[backgrounds[self.variant]]
        self.configure(
            background=background,
            foreground=tinta_para(background),
            activebackground=colors["secondary_hover"],
            activeforeground=tinta_para(colors["secondary_hover"]),
            disabledforeground=colors["disabled"],
            highlightbackground=colors["text"] if str(self.tk.call("focus")) == str(self) else background,
            highlightcolor=colors["text"],
        )


class IconButton(Button):
    """Icon plus a short readable name; the tooltip repeats that name on focus."""

    def __init__(self, parent: tk.Misc, *, icon: str, text: str, **kwargs) -> None:
        if not text.strip():
            raise ValueError("Icon buttons require an accessible name")
        super().__init__(parent, text=f"{icon} {text}", **kwargs)
        self.tooltip = ToolTip(self, lambda: text)
        self.bind("<FocusIn>", self.tooltip._schedule, add="+")
        self.bind("<FocusOut>", self.tooltip._hide, add="+")
        self.bind("<Destroy>", self.tooltip._hide, add="+")


class StatusBadge(ThemedComponent, tk.Label):
    """Status always has text; color and optional icon are secondary cues."""

    def __init__(self, parent: tk.Misc, *, text: str, kind: str = "neutral", icon: str = "") -> None:
        self.kind = kind
        super().__init__(
            parent,
            text=f"{icon} {text}".strip(),
            font=(FONT_UI, BASE_FONT_PT),
            padx=SPACING[1],
            pady=SPACING[0],
            borderwidth=COMPONENT_BORDER,
            relief="solid",
        )
        self.watch_theme()

    def refresh_theme(self) -> None:
        colors = self.palette
        foreground = colors.get(
            {"success": "success", "warning": "warning", "error": "error", "info": "text_secondary"}.get(
                self.kind, "text"
            ),
            colors["text"],
        )
        if contraste(foreground, colors["surface"]) < 4.5:
            foreground = colors["text"]
        self.configure(background=colors["surface"], foreground=foreground)


class SegmentedControl(ThemedComponent, tk.Frame):
    """Two to four exclusive options with one callback per actual change."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        options: Sequence[tuple[str, str]],
        value: str,
        command: Callable[[str], None] | None = None,
    ) -> None:
        keys = [key for key, _ in options]
        if not 2 <= len(keys) <= 4 or len(set(keys)) != len(keys) or value not in keys:
            raise ValueError("Expected two to four unique options and a valid selection")
        super().__init__(parent)
        self.value = value
        self.command = command
        self.buttons: dict[str, Button] = {}
        for index, (key, label) in enumerate(options):
            button = Button(
                self,
                text=label,
                variant="primary" if key == value else "secondary",
                command=lambda key=key: self.select(key),
            )
            button.grid(row=0, column=index, sticky="ew")
            button.configure(relief="sunken" if key == value else "flat")
            button.bind("<Left>", lambda _event, key=key: self._step(key, -1))
            button.bind("<Right>", lambda _event, key=key: self._step(key, 1))
            self.columnconfigure(index, weight=1)
            self.buttons[key] = button
        self.watch_theme()

    def select(self, value: str) -> None:
        """Change selection without redundant callbacks."""
        if value not in self.buttons:
            raise ValueError("Unknown option")
        if self.value == value:
            return
        self.value = value
        for key, button in self.buttons.items():
            button.variant = "primary" if key == value else "secondary"
            button.configure(relief="sunken" if key == value else "flat")
            button.refresh_theme()
        if self.command:
            self.command(value)

    def _step(self, value: str, offset: int) -> str:
        keys = list(self.buttons)
        target = keys[(keys.index(value) + offset) % len(keys)]
        self.select(target)
        self.buttons[target].focus_set()
        return "break"

    def refresh_theme(self) -> None:
        self.configure(background=self.palette["surface"])


class OptionCard(ThemedComponent, tk.Frame):
    """A native radio with explanatory text and a shared group variable."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        variable: tk.StringVar,
        value: str,
        text: str,
        description: str,
        command: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent, borderwidth=COMPONENT_BORDER, relief="solid", padx=SPACING[2], pady=SPACING[1])
        self.radio = tk.Radiobutton(
            self,
            variable=variable,
            value=value,
            text=text,
            command=command,
            anchor="w",
            takefocus=True,
            font=(FONT_HEADING, BASE_FONT_PT),
        )
        self.radio.pack(fill="x")
        self.description = tk.Label(
            self, text=description, anchor="w", justify="left", wraplength=COMPONENT_WRAP, font=(FONT_UI, BASE_FONT_PT)
        )
        self.description.pack(fill="x", padx=SPACING[3])
        self.description.bind("<Button-1>", lambda _event: self.radio.invoke())
        self.watch_theme()

    def refresh_theme(self) -> None:
        colors = self.palette
        self.configure(background=colors["surface"])
        self.radio.configure(
            background=colors["surface"],
            foreground=colors["text"],
            activebackground=colors["surface_alt"],
            activeforeground=colors["text"],
            selectcolor=colors["surface"],
            highlightcolor=colors["text"],
        )
        self.description.configure(background=colors["surface"], foreground=colors["text_secondary"])


class LabeledField(ThemedComponent, tk.Frame):
    """Labeled entry with explicit missing/locked state text and preserved values."""

    def __init__(
        self, parent: tk.Misc, *, label: str, state: str = "normal", translate: Callable[..., str] | None = None
    ) -> None:
        super().__init__(parent, highlightthickness=COMPONENT_BORDER, padx=SPACING[1], pady=SPACING[1])
        self.translate = translate or I18n().t
        self.variable = tk.StringVar(self)
        self.label = tk.Label(self, text=label, anchor="w", font=(FONT_UI, BASE_FONT_PT))
        self.label.pack(fill="x")
        self.entry = tk.Entry(
            self,
            textvariable=self.variable,
            font=(FONT_UI, BASE_FONT_PT),
            highlightthickness=FOCUS_BORDER,
            relief="flat",
        )
        self.entry.pack(fill="x", pady=SPACING[0])
        self.state_label = tk.Label(self, anchor="w", font=(FONT_UI, BASE_FONT_PT))
        self.state_label.pack(fill="x")
        self.set_state(state)
        self.watch_theme()

    def set_state(self, state: str) -> None:
        """Update both editability and a textual state indicator."""
        if state not in ("normal", "missing", "locked"):
            raise ValueError("Unknown field state")
        self.field_state = state
        self.entry.configure(state="readonly" if state == "locked" else "normal")
        self.state_label.configure(text="" if state == "normal" else self.translate(f"component.field_{state}"))
        self.refresh_theme()

    def refresh_theme(self) -> None:
        colors = self.palette
        border = colors["warning"] if self.field_state == "missing" else colors["border"]
        self.configure(background=colors["surface"], highlightbackground=border)
        for label in (self.label, self.state_label):
            label.configure(background=colors["surface"], foreground=colors["text"])
        self.entry.configure(
            background=colors["field"],
            readonlybackground=colors["surface_alt"],
            foreground=colors["text"],
            insertbackground=colors["text"],
            highlightbackground=border,
            highlightcolor=colors["text"],
            selectbackground=colors["highlight"],
            selectforeground=colors["highlight_text"],
        )


class Keycap(StatusBadge):
    """Compact, readable keyboard shortcut notation."""

    def __init__(self, parent: tk.Misc, *, text: str) -> None:
        super().__init__(parent, text=text)
        self.configure(font=(FONT_MONO, BASE_FONT_PT))
