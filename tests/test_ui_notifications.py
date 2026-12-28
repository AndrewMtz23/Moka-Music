"""Integration of the notification queue with actual Tk windows."""

import ctypes
import tkinter as tk
import unittest
from tkinter import ttk

from app.i18n import I18n
from app.ui.components.notifications import ToastHost
from app.ui.theme import StyleManager
from app.ui_helpers.feedback import show_toast
from app.ui_helpers.window_geometry import monitor_work_area


class ToastTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.attributes("-alpha", 0)
        self.root.geometry("800x600")
        self.addCleanup(self.root.destroy)
        self.theme = StyleManager(self.root)
        self.root.update()
        self.now = 0.0
        self.host = ToastHost(self.root, clock=lambda: self.now, translate=I18n("en").t)

    def test_three_windows_and_action_consumes_once_promoting_queue(self):
        calls = []
        first = self.host.show("Moved", action_label="Undo", action=lambda: calls.append("undo"))
        for index in range(4):
            self.host.show(str(index))
        self.assertEqual(len(self.host.views), 3)
        self.host.views[first.id].action_button.invoke()
        self.host.activate(first.id)
        self.assertEqual(calls, ["undo"])
        self.assertEqual([item.message for item in self.host.manager.visible], ["0", "1", "2"])

    def test_error_persists_and_theme_updates_existing_windows(self):
        item = self.host.show("Failed", kind="error")
        view = self.host.views[item.id]
        self.now = 60
        self.host.tick()
        self.assertIn(item.id, self.host.views)
        self.theme.set_theme("dark")
        self.assertEqual(view.cget("background"), self.theme.get_theme_colors()["surface"])
        view.close_button.invoke()
        self.assertNotIn(item.id, self.host.views)

    def test_show_does_not_take_focus_and_keyboard_action_pauses_then_restores(self):
        entry = tk.Entry(self.root)
        entry.pack()
        entry.focus_force()
        self.root.update()
        item = self.host.show("Saved")
        self.root.update()
        self.assertEqual(self.root.focus_get(), entry)
        self.host.focus_latest()
        self.root.update()
        self.now = 10
        self.host.tick()
        self.assertIn(item.id, self.host.views)
        view = self.host.views[item.id]
        view.close_button.event_generate("<Escape>")
        self.root.update()
        self.assertEqual(self.root.focus_get(), entry)

    def test_callback_failure_is_reported_as_persistent_error(self):
        def fail():
            raise ValueError("Unable to undo")

        item = self.host.show("Saved", action_label="Undo", action=fail)
        self.host.activate(item.id)
        self.host.activate(item.id)
        self.assertEqual(len(self.host.manager.visible), 1)
        error = self.host.manager.visible[0]
        self.assertEqual(error.kind, "error")
        self.assertIn("Unable to undo", error.message)

    def test_f8_cycles_through_all_visible_actions(self):
        first = self.host.show("Saved", action_label="Undo", action=lambda: None)
        last = self.host.show("Failed", kind="error")
        self.host.focus_latest()
        self.root.update()
        self.assertEqual(self.root.focus_get(), self.host.views[last.id].close_button)
        self.host.focus_latest()
        self.root.update()
        self.assertEqual(self.root.focus_get(), self.host.views[first.id].action_button)

    def test_shared_entrypoint_reuses_host_and_has_five_second_default(self):
        show_toast(self.root, "One")
        show_toast(self.root, "Two")
        self.assertEqual([item.message for item in self.host.manager.visible], ["One", "Two"])
        self.assertEqual(self.host.manager.visible[0].duration, 5000)

    def test_destroy_cancels_tick_and_releases_windows(self):
        self.host.show("Saved")
        after_id = self.host.after_id
        self.host.destroy()
        self.assertEqual(self.host.views, {})
        self.assertNotIn(after_id, self.root.tk.call("after", "info"))
        self.assertIsNone(getattr(self.root, "toast_host", None))

    def test_native_combobox_popdown_does_not_break_theme_or_notification_clock(self):
        combo = ttk.Combobox(self.root, values=("One", "Two"), state="readonly")
        combo.pack()
        self.root.update()
        item = self.host.show("Saved")
        self.root.tk.call("ttk::combobox::Post", str(combo))
        try:
            self.root.update()
            self.assertIn("popdown", str(self.root.tk.call("focus")))
            self.theme.set_theme("dark")
            self.now = 1
            self.host.tick()
            self.assertEqual(item.remaining, 4000)
            self.assertIsNotNone(self.host.after_id)
        finally:
            self.root.tk.call("ttk::combobox::Unpost", str(combo))

    def test_hidden_owner_preserves_lifetime_until_visible(self):
        self.root.withdraw()
        self.root.update()
        item = self.host.show("Saved")
        self.now = 20
        self.host.tick()
        self.assertIn(item.id, self.host.views)
        self.assertEqual(item.remaining, 5000)
        self.root.deiconify()
        self.root.update()
        self.now = 21
        self.host.tick()
        self.assertEqual(item.remaining, 4000)

    def test_persistent_error_does_not_poll_and_monitor_queries_reuse_native_types(self):
        self.host.show("Failed", kind="error")
        self.assertIsNone(self.host.after_id)
        monitor_work_area(self.root)
        cached_types = len(ctypes._pointer_type_cache)
        for _ in range(20):
            monitor_work_area(self.root)
        self.assertEqual(len(ctypes._pointer_type_cache), cached_types)


if __name__ == "__main__":
    unittest.main()
