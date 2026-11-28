import json
import unittest
from pathlib import Path

from scripts.validate_scene_timeline import validate

ROOT = Path(__file__).resolve().parents[1]


class OpeningSceneTimelineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = json.loads((ROOT / "database/scene_timeline_1991-09-01.json").read_text(encoding="utf-8"))
        self.roster = json.loads((ROOT / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        self.locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
        self.registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))

    def test_full_scene_timeline_validates(self):
        self.assertEqual(validate(self.timeline, self.roster, self.locations, self.registry), [])
        self.assertEqual(len(self.timeline["events"]), 8)

    def test_timeline_does_not_create_live_states_or_exact_times(self):
        self.assertFalse(self.timeline["live_npc_states_created"])
        self.assertFalse(self.timeline["persistent_npc_positions_created"])
        self.assertFalse(self.timeline["persistent_knowledge_states_created"])
        self.assertIsNone(self.timeline["exact_clock_time"])

    def test_unknown_npc_is_rejected(self):
        self.timeline["events"][0]["participant_npc_ids"].append("made_up_student")
        self.assertTrue(any("not in the year roster" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))

    def test_unknown_location_is_rejected(self):
        self.timeline["events"][0]["location_sequence"] = ["made_up_corridor"]
        self.assertTrue(any("unknown location" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))

    def test_route_edge_must_match_scene_location_sequence(self):
        event = self.timeline["events"][1]
        event["movement_edge_ids"] = ["EDGE-PS7-1991-09-01-006"]
        self.assertTrue(any("does not match consecutive scene locations" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))

    def test_scene_password_grant_is_not_persistent(self):
        event = self.timeline["events"][-1]
        event["access_grant"]["scope"] = "persistent"
        self.assertTrue(any("must be scene-scoped" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))

    def test_knowledge_transfer_is_one_to_one_and_scene_scoped(self):
        event = self.timeline["events"][6]
        report = next(x for x in event["knowledge_events"] if x["type"] == "direct_report")
        self.assertEqual(report["sender_npc_id"], "percy_weasley")
        self.assertEqual(report["recipient_npc_id"], "harry_potter")
        report["recipient_npc_id"] = "made_up_student"
        self.assertTrue(any("sender and recipient must be present" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))

    def test_sorting_results_must_match_roster_house(self):
        event = self.timeline["events"][6]
        result = next(x for x in event["sorting_results"] if x["npc_id"] == "harry_potter")
        result["house"] = "史萊哲林"
        self.assertTrue(any("conflicts with roster house" in x for x in validate(self.timeline, self.roster, self.locations, self.registry)))


if __name__ == "__main__":
    unittest.main()
