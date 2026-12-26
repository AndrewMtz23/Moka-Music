"""Keyboard and state contracts of the reusable UI components."""

import tkinter as tk
import unittest
from tkinter import ttk
from unittest.mock import patch

from app.i18n import I18n
from app.ui.components import Button, DialogoBase, IconButton, LabeledField, OptionCard, SegmentedControl, StatusBadge
from app.ui.theme import StyleManager
from app.ui.tokens import THEME_PRESETS


class ComponentTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.attributes("-alpha", 0)
        self.addCleanup(self.root.destroy)
        self.theme = StyleManager(self.root)
        self.root.update()

    def test_segment_selection_is_exclusive_and_notifies_once_per_change(self):
        changes = []
        control = SegmentedControl(
            self.root, options=[("a", "Alpha"), ("b", "Beta")], value="a", command=changes.append
        )
        control.pack()
        self.assertEqual(control.buttons["a"].cget("relief"), "sunken")
        control.buttons["b"].invoke()
        control.buttons["b"].invoke()
        self.assertEqual(control.value, "b")
        self.assertEqual(changes, ["b"])
        self.assertEqual(control.buttons["a"].variant, "secondary")
        self.assertEqual(control.buttons["b"].variant, "primary")
        with self.assertRaises(ValueError):
            control.select("missing")

    def test_disabled_button_and_icon_name(self):
        calls = []
        button = Button(self.root, text="Save", command=lambda: calls.append("save"), state="disabled")
        button.invoke()
        self.assertEqual(calls, [])
        with self.assertRaises(ValueError):
            IconButton(self.root, icon="+", text="")
        icon = IconButton(self.root, icon="+", text="Add")
        self.assertIn("Add", icon.cget("text"))

    def test_existing_components_follow_all_palettes_without_recreation(self):
        badge = StatusBadge(self.root, text="Ready", kind="success")
        field = LabeledField(self.root, label="Title", translate=I18n("es").t)
        button = Button(self.root, text="Save")
        for name in (*THEME_PRESETS, "system"):
            self.theme.set_theme(name)
            colors = self.theme.get_theme_colors()
            self.assertEqual(badge.cget("background"), colors["surface"])
            self.assertEqual(field.entry.cget("background"), colors["field"])
            self.assertEqual(button.cget("background"), colors["primary"])

    def test_locked_field_keeps_value_and_has_textual_state(self):
        field = LabeledField(self.root, label="Title", translate=I18n("es").t)
        field.variable.set("Original")
        field.set_state("locked")
        field.entry.insert(0, "Changed")
        self.assertEqual(field.variable.get(), "Original")
        self.assertEqual(field.state_label.cget("text"), "Bloqueado")
        field.set_state("missing")
        self.assertEqual(field.state_label.cget("text"), "Falta")
        self.assertEqual(str(field.entry.cget("state")), "normal")

    def test_option_cards_share_radio_selection(self):
        variable = tk.StringVar(self.root, "one")
        first = OptionCard(self.root, variable=variable, value="one", text="One", description="First")
        second = OptionCard(self.root, variable=variable, value="two", text="Two", description="Second")
        second.radio.invoke()
        self.assertEqual(variable.get(), "two")
        first.radio.invoke()
        self.assertEqual(variable.get(), "one")

    def make_dialog(self, callback):
        dialog = DialogoBase(self.root, title="Test", subtitle="Details", primary_text="Save", command=callback)
        return dialog

    def press(self, widget, key):
        widget.focus_force()
        self.root.update()
        widget.event_generate(key)
        self.root.update()

    def test_dialog_enter_respects_multiline_disabled_and_cancel(self):
        calls = []
        dialog = self.make_dialog(lambda: calls.append("save"))
        self.assertEqual(dialog.cancel_button.cget("text"), "Cancelar")
        entry = tk.Entry(dialog.body)
        entry.pack()
        text = tk.Text(dialog.body, height=2)
        text.pack()
        dialog.open(initial_focus=entry)
        self.press(entry, "<Return>")
        self.assertEqual(calls, ["save"])
        self.press(text, "<Return>")
        self.assertEqual(calls, ["save"])
        dialog.primary_button.configure(state="disabled")
        self.press(entry, "<Return>")
        self.assertEqual(calls, ["save"])
        self.press(dialog.cancel_button, "<Return>")
        self.assertFalse(dialog.winfo_exists())

    def test_escape_restores_previous_modal_grab_and_focus(self):
        previous = tk.Toplevel(self.root)
        entry = tk.Entry(previous)
        entry.pack()
        previous.update()
        entry.focus_force()
        previous.grab_set()
        self.root.update()
        dialog = DialogoBase(previous, title="Nested", primary_text="Save", command=lambda: None)
        dialog.open()
        self.press(dialog.primary_button, "<Escape>")
        self.assertFalse(dialog.winfo_exists())
        self.assertEqual(self.root.grab_current(), previous)
        self.assertEqual(self.root.focus_get(), entry)

    def test_dialog_reveals_keyboard_focus_at_simulated_dpi_scales(self):
        original = self.root.tk.call("tk", "scaling")
        try:
            for factor in (1, 1.25, 1.5):
                self.root.tk.call("tk", "scaling", (96 / 72) * factor)
                dialog = self.make_dialog(lambda: None)
                fields = [LabeledField(dialog.body, label=f"Field {index}") for index in range(12)]
                for field in fields:
                    field.pack(fill="x")
                dialog.open(initial_focus=fields[0].entry)
                self.press(fields[-1].entry, "<Tab>")
                fields[-1].entry.focus_force()
                self.root.update()
                self.assertGreater(dialog.canvas.yview()[0], 0)
                self.assertGreaterEqual(fields[-1].entry.winfo_rooty(), dialog.canvas.winfo_rooty())
                self.assertLess(fields[-1].entry.winfo_rooty(), dialog.actions.winfo_rooty())
                dialog.close()
        finally:
            self.root.tk.call("tk", "scaling", original)

    def test_dialog_stays_on_owners_monitor(self):
        with (
            patch("app.ui_helpers.window_geometry.monitor_work_area", return_value=(-1920, 0, 0, 1080)),
            patch.object(self.root, "winfo_rootx", return_value=-1400),
        ):
            dialog = self.make_dialog(lambda: None)
            dialog.open()
            self.root.update()
            self.assertLess(dialog.winfo_x(), 0)
            self.assertGreaterEqual(dialog.winfo_x(), -1920)
            dialog.close()

    def test_initial_focus_uses_first_visible_enabled_field_in_layout_order(self):
        dialog = self.make_dialog(lambda: None)
        hidden = tk.Entry(dialog.body)
        disabled = ttk.Entry(dialog.body)
        disabled.pack()
        disabled.state(["disabled"])
        first = LabeledField(dialog.body, label="First")
        first.pack()
        second = tk.Text(dialog.body, height=2)
        second.pack()
        dialog.open()
        self.root.update()
        self.assertFalse(hidden.winfo_viewable())
        self.assertEqual(self.root.focus_get(), first.entry)
        dialog.close()


if __name__ == "__main__":
    unittest.main()
