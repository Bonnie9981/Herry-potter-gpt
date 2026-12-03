import json
import unittest
from pathlib import Path

from scripts.scene_knowledge_bridge import build_scene_knowledge_snapshot

ROOT = Path(__file__).resolve().parents[1]


class SceneKnowledgeBridgeTests(unittest.TestCase):
    def setUp(self):
        self.timeline = json.loads((ROOT / "database/scene_timeline_1991-09-01.json").read_text(encoding="utf-8"))

    def test_ps7_knowledge_events_build_ephemeral_snapshot(self):
        result = build_scene_knowledge_snapshot(self.timeline)
        self.assertEqual(result["status"], "ephemeral_scene_knowledge_ready")
        self.assertFalse(result["persistent_state_created"])
        self.assertEqual(result["group_broadcasts"], 0)
        self.assertEqual(result["transitive_reports"], 0)

    def test_harry_gets_observation_and_percy_report_only(self):
        result = build_scene_knowledge_snapshot(self.timeline)
        harry = result["npc_knowledge"]["harry_potter"]["knowledge"]
        self.assertEqual(len(harry["witnessed_events"]), 1)
        self.assertEqual(len(harry["heard_information"]), 1)
        self.assertIn("hook-nosed teacher", harry["witnessed_events"][0]["claim"])
        self.assertIn("Professor Snape", harry["heard_information"][0]["claim"])

    def test_report_remains_hearsay_for_harry(self):
        result = build_scene_knowledge_snapshot(self.timeline)
        claim = result["npc_knowledge"]["harry_potter"]["knowledge"]["heard_information"][0]["claim"]
        access = result["knowledge_access"][f"harry_potter:{claim}"]
        self.assertEqual(access["epistemic_status"], "hearsay")
        self.assertTrue(access["attribution_required"])

    def test_percy_is_sender_and_ron_receives_no_transitive_report(self):
        result = build_scene_knowledge_snapshot(self.timeline)
        self.assertEqual(len(result["npc_knowledge"]["percy_weasley"]["knowledge"]["confirmed"]), 1)
        self.assertNotIn("ron_weasley", result["npc_knowledge"])

    def test_direct_report_requires_prior_knowledge(self):
        event = next(x for x in self.timeline["events"] if x.get("knowledge_events"))
        report = next(x for x in event["knowledge_events"] if x["type"] == "direct_report")
        saved = report.pop("sender_precondition")
        try:
            with self.assertRaises(ValueError):
                build_scene_knowledge_snapshot(self.timeline)
        finally:
            report["sender_precondition"] = saved

    def test_no_identity_is_added_to_harrys_direct_observation(self):
        result = build_scene_knowledge_snapshot(self.timeline)
        claim = result["npc_knowledge"]["harry_potter"]["knowledge"]["witnessed_events"][0]["claim"]
        self.assertNotIn("Snape", claim)


if __name__ == "__main__":
    unittest.main()
