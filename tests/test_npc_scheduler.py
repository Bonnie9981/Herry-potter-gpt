import unittest

from scripts.npc_scheduler import evaluate_npc_schedule


class NPCSchedulerTests(unittest.TestCase):
    def make_npc(self, schedule=None):
        return {"npc_id": "npc-1", "schedule": schedule or []}

    def test_empty_schedule_is_unknown_not_free(self):
        result = evaluate_npc_schedule(self.make_npc(), "1991-09-02T10:00:00")
        self.assertEqual(result["status"], "unknown")
        self.assertIsNone(result["location_id"])
        self.assertIn("does not prove free time", result["reason"])

    def test_unverified_schedule_is_not_used(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "activity": "lesson", "source_status": "unverified"}
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00")["status"], "unknown")

    def test_daily_explicit_schedule_is_resolved(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "activity": "lesson", "location_id": "classroom", "source_status": "simulation_rule", "rule_id": "RULE-LESSON-01"}
        result = evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00", {"RULE-LESSON-01"})
        self.assertEqual(result["status"], "scheduled")
        self.assertEqual(result["location_id"], "classroom")

    def test_weekly_schedule_respects_day_pattern(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "weekly", "day_pattern": "Monday", "activity": "club", "source_status": "player_custom"}
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00")["status"], "scheduled")
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-03T09:30:00")["status"], "unknown")

    def test_once_schedule_requires_exact_date(self):
        entry = {"schedule_id": "s1", "date": "1991-09-02", "start": "09:00", "end": "10:00", "recurrence": "once", "activity": "appointment", "source_status": "player_custom"}
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00")["status"], "scheduled")
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-03T09:30:00")["status"], "unknown")

    def test_exception_suppresses_schedule_entry(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "exceptions": ["1991-09-02"], "activity": "lesson", "source_status": "simulation_rule", "rule_id": "RULE-LESSON-01"}
        self.assertEqual(evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00", {"RULE-LESSON-01"})["status"], "unknown")

    def test_equal_priority_overlap_is_reported_as_conflict(self):
        entries = [
            {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "activity": "lesson A", "priority": 1, "source_status": "simulation_rule", "rule_id": "RULE-CLUB-01"},
            {"schedule_id": "s2", "start": "09:30", "end": "10:30", "recurrence": "daily", "activity": "lesson B", "priority": 1, "source_status": "simulation_rule", "rule_id": "RULE-CLUB-02"},
        ]
        result = evaluate_npc_schedule(self.make_npc(entries), "1991-09-02T09:45:00", {"RULE-CLUB-01", "RULE-CLUB-02"})
        self.assertEqual(result["status"], "conflict")
        self.assertEqual(set(result["candidates"]), {"s1", "s2"})

    def test_simulation_rule_requires_activation_and_rule_id(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "activity": "lesson", "source_status": "simulation_rule", "rule_id": "RULE-01"}
        inactive = evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00")
        self.assertEqual(inactive["status"], "unknown")
        self.assertIn("not activated", inactive["rejected_entries"][0]["reason"])
        active = evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00", {"RULE-01"})
        self.assertEqual(active["status"], "scheduled")

    def test_simulation_rule_without_rule_id_is_rejected(self):
        entry = {"schedule_id": "s1", "start": "09:00", "end": "10:00", "recurrence": "daily", "activity": "lesson", "source_status": "simulation_rule"}
        result = evaluate_npc_schedule(self.make_npc([entry]), "1991-09-02T09:30:00", {"RULE-01"})
        self.assertEqual(result["status"], "unknown")
        self.assertIn("no rule_id", result["rejected_entries"][0]["reason"])

    def test_invalid_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_npc_schedule(self.make_npc(), "not-a-date")


if __name__ == "__main__":
    unittest.main()
