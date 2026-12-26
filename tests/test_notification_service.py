"""Deterministic notification timing and action ownership."""

import unittest

from app.services.notification_service import GestorAvisos


class NotificationServiceTests(unittest.TestCase):
    def test_fifo_queue_starts_time_only_when_visible(self):
        manager = GestorAvisos()
        items = [manager.show(str(index)) for index in range(5)]
        self.assertEqual([item.id for item in manager.visible], [item.id for item in items[:3]])
        manager.advance(4000)
        manager.close(items[1].id)
        self.assertEqual([item.message for item in manager.visible], ["0", "2", "3"])
        manager.advance(1000)
        self.assertEqual([item.message for item in manager.visible], ["3", "4"])
        self.assertEqual([item.remaining for item in manager.visible], [4000, 5000])

    def test_hover_and_focus_pause_independently_and_resume_remaining_time(self):
        manager = GestorAvisos()
        item = manager.show("Saved")
        manager.advance(2000)
        manager.set_paused(item.id, "hover", True)
        manager.set_paused(item.id, "focus", True)
        manager.advance(6000)
        manager.set_paused(item.id, "hover", False)
        manager.advance(6000)
        self.assertEqual(item.remaining, 3000)
        manager.set_paused(item.id, "focus", False)
        manager.advance(2999)
        self.assertEqual(len(manager.visible), 1)
        manager.advance(1)
        self.assertEqual(manager.visible, ())

    def test_errors_persist_until_closed_even_with_explicit_duration(self):
        manager = GestorAvisos()
        item = manager.show("Failed", kind="error", duration_ms=1)
        manager.advance(100000)
        self.assertIsNone(item.remaining)
        self.assertEqual(manager.visible, (item,))
        manager.close(item.id)
        self.assertEqual(manager.visible, ())

    def test_action_is_claimed_only_once_before_callback_runs(self):
        calls = []
        manager = GestorAvisos()
        item = manager.show("Moved", action_label="Undo", action=lambda: calls.append("undone"))
        action = manager.take_action(item.id)
        self.assertIsNone(manager.take_action(item.id))
        self.assertEqual(manager.visible, ())
        action()
        self.assertEqual(calls, ["undone"])

    def test_invalid_input_does_not_change_queue(self):
        manager = GestorAvisos()
        for options in ({"duration_ms": 0}, {"duration_ms": -1}, {"action": lambda: None}):
            with self.assertRaises(ValueError):
                manager.show("Invalid", **options)
        with self.assertRaises(ValueError):
            manager.advance(-1)
        self.assertEqual(manager.visible, ())

    def test_unknown_kind_falls_back_to_information_and_closed_action_is_gone(self):
        manager = GestorAvisos()
        item = manager.show("Unknown", kind="other", action_label="Undo", action=lambda: None)
        self.assertEqual(item.kind, "info")
        manager.close(item.id)
        self.assertIsNone(manager.take_action(item.id))


if __name__ == "__main__":
    unittest.main()
