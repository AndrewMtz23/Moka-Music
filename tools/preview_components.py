"""Development-only component gallery: python -m tools.preview_components."""

# Native ttk.Frame includes the Tk geometry-manager ancestor classes.
# pylint: disable=too-many-ancestors

import argparse
import tkinter as tk
from tkinter import ttk

from app.i18n import I18n
from app.ui.components import (
    Button,
    DialogoBase,
    IconButton,
    Keycap,
    LabeledField,
    OptionCard,
    SegmentedControl,
    StatusBadge,
)
from app.ui.theme import StyleManager
from app.ui.tokens import BASE_FONT_PT, FONT_UI, PREVIEW_SIZE, SPACING, THEME_PRESETS
from app.ui_helpers.feedback import show_toast


class ComponentPreview(ttk.Frame):
    """Exercise all controls without configuration, audio or library side effects."""

    def __init__(self, root: tk.Tk, *, language: str = "es", theme: str = "dark") -> None:
        viewport = ttk.Frame(root)
        viewport.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(viewport, highlightthickness=0)
        scrollbar = ttk.Scrollbar(viewport, orient="vertical", command=self.canvas.yview)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        super().__init__(self.canvas, padding=SPACING[4])
        body_window = self.canvas.create_window(0, 0, window=self, anchor="nw")
        self.bind("<Configure>", lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda event: self.canvas.itemconfigure(body_window, width=event.width))
        self.root = root
        self.i18n = I18n(language)
        self.style = StyleManager(root)
        self.style.set_theme(theme)
        self.theme_name = theme
        self.canvas.configure(background=self.style.get_theme_colors()["surface"])
        self.build()

    def build(self) -> None:
        """Rebuild translated labels only when the sample language changes."""
        for child in self.winfo_children():
            child.destroy()
        t = self.i18n.t
        self.root.title(t("component.demo_title"))
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, SPACING[3]))
        ttk.Label(header, text=t("component.demo_title"), style="Title.TLabel").pack(side="left")
        languages = ttk.Combobox(
            header, values=(t("menu.language_es"), t("menu.language_en")), state="readonly", width=12
        )
        languages.current(0 if self.i18n.language == "es" else 1)
        languages.pack(side="right", padx=SPACING[1])
        languages.bind(
            "<<ComboboxSelected>>", lambda _event: self.set_language("es" if languages.current() == 0 else "en")
        )
        choices = (*THEME_PRESETS, "system")
        labels = [t(f"theme_settings.{name}") for name in choices]
        themes = ttk.Combobox(header, values=labels, state="readonly")
        self.theme_picker = themes
        themes.current(choices.index(self.theme_name))
        themes.pack(side="right")
        themes.bind("<<ComboboxSelected>>", lambda _event: self.set_theme(choices[themes.current()]))

        buttons = self.section("component.demo_buttons")
        for variant in ("primary", "secondary", "ghost", "danger"):
            Button(buttons, text=t(f"component.demo_{variant}"), variant=variant).pack(side="left", padx=SPACING[0])
        Button(buttons, text=t("component.demo_disabled"), state="disabled", variant="secondary").pack(
            side="left", padx=SPACING[0]
        )
        IconButton(buttons, icon="↻", text=t("component.demo_refresh"), variant="ghost").pack(
            side="left", padx=SPACING[0]
        )

        statuses = self.section("component.demo_statuses")
        for kind in ("success", "warning", "error", "info", "neutral"):
            StatusBadge(statuses, text=t(f"component.demo_{kind}"), kind=kind).pack(side="left", padx=SPACING[0])

        selection = self.section("component.demo_selection")
        self.segment = SegmentedControl(
            selection, options=[("all", t("component.demo_all")), ("review", t("component.demo_review"))], value="all"
        )
        self.segment.pack(side="left", fill="x", expand=True)
        Keycap(selection, text="Ctrl + S").pack(side="left", padx=SPACING[3])

        cards = self.section("component.demo_cards")
        self.scope = tk.StringVar(self, "selection")
        for value in ("selection", "all"):
            OptionCard(
                cards,
                variable=self.scope,
                value=value,
                text=t(f"component.demo_scope_{value}"),
                description=t(f"component.demo_scope_{value}_help"),
            ).pack(side="left", fill="both", expand=True, padx=SPACING[0])

        fields = self.section("component.demo_fields")
        self.fields = []
        for state in ("normal", "missing", "locked"):
            field = LabeledField(fields, label=t("preview.title_field"), state=state, translate=t)
            field.variable.set(t("component.demo_sample") if state != "missing" else "")
            field.pack(side="left", fill="x", expand=True, padx=SPACING[0])
            self.fields.append(field)

        actions = self.section("component.demo_interactions")
        Button(actions, text=t("component.demo_dialog"), variant="secondary", command=self.open_dialog).pack(
            side="left"
        )
        Button(
            actions, text=t("component.demo_notifications"), variant="secondary", command=self.show_notifications
        ).pack(side="left", padx=SPACING[1])
        ttk.Label(self, text=t("component.demo_keyboard"), wraplength=PREVIEW_SIZE[0] - SPACING[4] * 2).pack(
            fill="x", pady=SPACING[3]
        )

    def section(self, key: str) -> ttk.Frame:
        """Add one labeled catalog row."""
        frame = ttk.LabelFrame(self, text=self.i18n.t(key), padding=SPACING[1])
        frame.pack(fill="x", pady=SPACING[0])
        return frame

    def set_theme(self, name: str) -> None:
        """Refresh existing controls without rebuilding the gallery."""
        self.theme_name = name
        self.theme_picker.current((*THEME_PRESETS, "system").index(name))
        self.style.set_theme(name)
        self.canvas.configure(background=self.style.get_theme_colors()["surface"])

    def set_language(self, language: str) -> None:
        """Switch the developer sample's translated copy."""
        self.i18n.set_language(language)
        self.build()

    def open_dialog(self) -> DialogoBase:
        """Open a sample modal with native fields and a multiline comment."""
        t = self.i18n.t
        dialog = DialogoBase(
            self.root,
            title=t("component.demo_dialog"),
            subtitle=t("component.demo_dialog_help"),
            primary_text=t("component.demo_save"),
            command=lambda: self._save(dialog),
            translate=t,
        )
        title = LabeledField(dialog.body, label=t("preview.title_field"), translate=t)
        title.pack(fill="x", pady=SPACING[1])
        ttk.Label(dialog.body, text=t("preview.comment")).pack(anchor="w")
        # A native Text deliberately exercises the Enter exception in DialogoBase.
        colors = self.style.get_theme_colors()
        comment = tk.Text(
            dialog.body,
            height=4,
            font=(FONT_UI, BASE_FONT_PT),
            background=colors["field"],
            foreground=colors["text"],
            insertbackground=colors["text"],
            selectbackground=colors["highlight"],
            selectforeground=colors["highlight_text"],
        )
        comment.pack(fill="both", expand=True)
        dialog.open(initial_focus=title.entry)
        return dialog

    def _save(self, dialog: DialogoBase) -> None:
        dialog.close()
        show_toast(self.root, self.i18n.t("component.demo_saved"), translate=self.i18n.t)

    def show_notifications(self) -> None:
        """Show success, info and persistent error with one optional action."""
        t = self.i18n.t
        show_toast(
            self.root,
            t("component.demo_saved"),
            action_label=t("component.demo_undo"),
            action=lambda: show_toast(self.root, t("component.demo_undone"), kind="info", translate=t),
            translate=t,
        )
        show_toast(self.root, t("component.demo_information"), kind="info", translate=t)
        show_toast(self.root, t("component.demo_failed"), kind="error", translate=t)


def main() -> None:
    """Launch an isolated sample; no production menu or config entry is added."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", choices=(*THEME_PRESETS, "system"), default="dark")
    parser.add_argument("--language", choices=("es", "en"), default="es")
    args = parser.parse_args()
    root = tk.Tk()
    root.geometry(f"{PREVIEW_SIZE[0]}x{PREVIEW_SIZE[1]}")
    ComponentPreview(root, theme=args.theme, language=args.language)
    root.mainloop()


if __name__ == "__main__":
    main()
