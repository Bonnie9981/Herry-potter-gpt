from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_host_scene_context import build_host_scene_context


def load_json(relative_path: str) -> dict:
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


class HostSceneContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.timeline = load_json("database/scene_timeline_1991-09-01.json")
        cls.profiles = load_json("database/npc_reference_profiles.json")
        locations = load_json("database/locations.json")
        cls.location_ids = {
            item["location_id"]
            for item in locations["locations"]
        }

    def build(self, through_sequence=None):
        return build_host_scene_context(
            self.timeline,
            self.profiles,
            known_location_ids=self.location_ids,
            through_sequence=through_sequence,
        )

    def test_compiles_all_eight_ordered_scene_packets(self):
        packet = self.build()
        self.assertEqual(packet["status"], "host_scene_context_ready")
        self.assertEqual(packet["events_included"], 8)
        self.assertEqual(
            [event["sequence"] for event in packet["event_packets"]],
            list(range(1, 9)),
        )

    def test_scene_actor_locations_are_event_scoped(self):
        packet = self.build()
        for event in packet["event_packets"]:
            expected_location = event["location_sequence"][-1]
            for actor in event["scene_actor_states"]:
                self.assertEqual(actor["scene_location_id_at_event_end"], expected_location)
                self.assertEqual(actor["scene_location_scope_event_id"], event["event_id"])
                self.assertFalse(actor["persistent_state_created"])

    def test_unknown_time_and_duration_are_not_filled(self):
        packet = self.build()
        self.assertIsNone(packet["exact_clock_time"])
        for event in packet["event_packets"]:
            self.assertIsNone(event["timestamp"])
            self.assertIsNone(event["duration_minutes"])

    def test_no_persistent_npc_world_or_player_state_is_created(self):
        packet = self.build()
        self.assertFalse(packet["persistent_npc_states_created"])
        self.assertFalse(packet["persistent_world_state_created"])
        self.assertFalse(packet["player_save_created"])

    def test_knowledge_does_not_leak_before_its_scene_event(self):
        before_sorting = self.build(through_sequence=6)
        after_sorting = self.build(through_sequence=7)

        before_knowledge = before_sorting["event_packets"][-1]["knowledge_snapshot"]["npc_knowledge"]
        self.assertNotIn("harry_potter", before_knowledge)

        after_knowledge = after_sorting["event_packets"][-1]["knowledge_snapshot"]["npc_knowledge"]
        self.assertIn("harry_potter", after_knowledge)
        self.assertIn("percy_weasley", after_knowledge)
        self.assertEqual(
            len(after_knowledge["harry_potter"]["knowledge"]["heard_information"]),
            1,
        )
        self.assertEqual(
            len(after_knowledge["ron_weasley"]["knowledge"]["heard_information"])
            if "ron_weasley" in after_knowledge else 0,
            0,
        )

    def test_incomplete_groups_are_not_expanded(self):
        packet = self.build()
        first_event = packet["event_packets"][0]
        self.assertTrue(first_event["participant_groups"])
        self.assertEqual(
            first_event["participant_group_completeness"],
            "incomplete_or_not_individually_enumerated",
        )
        self.assertEqual(
            first_event["participant_npc_ids"],
            self.timeline["events"][0]["participant_npc_ids"],
        )

    def test_missing_npc_profile_fails_closed(self):
        altered = json.loads(json.dumps(self.timeline))
        altered["events"][0]["participant_npc_ids"].append("unknown_test_npc")
        with self.assertRaisesRegex(ValueError, "has no reference profile"):
            build_host_scene_context(
                altered,
                self.profiles,
                known_location_ids=self.location_ids,
            )

    def test_missing_location_fails_closed(self):
        altered = json.loads(json.dumps(self.timeline))
        altered["events"][0]["location_sequence"].append("unknown_test_location")
        with self.assertRaisesRegex(ValueError, "unknown location IDs"):
            build_host_scene_context(
                altered,
                self.profiles,
                known_location_ids=self.location_ids,
            )

    def test_future_events_are_excluded_from_partial_packet(self):
        packet = self.build(through_sequence=3)
        self.assertEqual(packet["events_included"], 3)
        self.assertEqual(packet["event_packets"][-1]["event_id"], "SCENE-PS7-003")


if __name__ == "__main__":
    unittest.main()
