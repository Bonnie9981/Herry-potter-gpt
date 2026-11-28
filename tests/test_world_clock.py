import unittest
from scripts.world_clock import advance_clock, build_action_record

class WorldClockTests(unittest.TestCase):
    def test_advances_across_midnight_and_month(self):
        result=advance_clock("1991-09-30T23:45:00",30)
        self.assertEqual(result["ended_at"],"1991-10-01T00:15:00")
    def test_preserves_timezone_offset(self):
        result=advance_clock("1991-09-01T09:00:00+01:00",60)
        self.assertEqual(result["ended_at"],"1991-09-01T10:00:00+01:00")
    def test_rejects_bool_and_negative_duration(self):
        for value in (True,-1):
            with self.assertRaises(ValueError): advance_clock("1991-09-01T09:00:00",value)
    def test_uk_summer_time_transition_uses_elapsed_minutes(self):
        result=advance_clock("2024-03-31T00:30:00",60,timezone_name="Europe/London")
        self.assertEqual(result["ended_at"],"2024-03-31T02:30:00+01:00")
    def test_action_record_links_event_and_clock(self):
        action=build_action_record(action_id="a1",actor_id="p1",action_type="walk",
            start_iso="1991-09-01T09:00:00",duration_minutes=12,
            location_before="library",location_after="great_hall",
            outcome="success",event_id="e1")
        self.assertEqual(action["ended_at"],"1991-09-01T09:12:00")
        self.assertEqual(action["event_id"],"e1")
    def test_resolved_action_requires_event_id(self):
        with self.assertRaises(ValueError):
            build_action_record(action_id="a1",actor_id="p1",action_type="read",
                start_iso="1991-09-01T09:00:00",duration_minutes=5,
                location_before="library",location_after="library",outcome="success")

if __name__=="__main__": unittest.main()
