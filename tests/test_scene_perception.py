import unittest

from scripts.scene_perception import resolve_scene_perception
from scripts.npc_knowledge import apply_observation, knowledge_access


class ScenePerceptionTests(unittest.TestCase):
    def setUp(self):
        self.event = {"event_id": "EVT-SCENE-01", "location_id": "unknown_location"}

    def sight(self, **overrides):
        data = {
            "claim": "A glass vase shattered",
            "modality": "sight",
            "attention_confirmed": True,
            "timing_overlap_confirmed": True,
            "line_of_sight_clear": True,
            "visual_obstruction": False,
        }
        data.update(overrides)
        return data

    def hearing(self, **overrides):
        data = {
            "claim": "Someone whispered a warning",
            "modality": "hearing",
            "attention_confirmed": True,
            "timing_overlap_confirmed": True,
            "audibility_confirmed": True,
            "sound_obstruction": False,
        }
        data.update(overrides)
        return data

    def test_explicit_visual_evidence_is_assigned_only_to_named_observer(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight()]}])
        self.assertEqual(len(result["observations_by_npc"]["alice"]), 1)
        self.assertEqual(result["observations_by_npc"]["alice"][0]["acquisition_channel"], "direct_observation")
        self.assertNotIn("bob", result["observations_by_npc"])

    def test_explicit_hearing_evidence_uses_hearing_channel(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.hearing()]}])
        self.assertEqual(result["observations_by_npc"]["alice"][0]["acquisition_channel"], "direct_hearing")

    def test_event_participant_status_does_not_grant_perception(self):
        self.event["participants"] = ["alice", "bob"]
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight()]}])
        self.assertNotIn("bob", result["observations_by_npc"])

    def test_unknown_line_of_sight_fails_closed(self):
        claim = self.sight()
        del claim["line_of_sight_clear"]
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [claim]}])
        self.assertEqual(result["observations_by_npc"]["alice"], [])
        self.assertEqual(result["rejected_claims"][0]["reason"], "line_of_sight_not_confirmed_clear")

    def test_obstruction_blocks_visual_perception(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight(visual_obstruction=True)]}])
        self.assertEqual(result["observations_by_npc"]["alice"], [])

    def test_unknown_audibility_fails_closed(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.hearing(audibility_confirmed=None)]}])
        self.assertEqual(result["observations_by_npc"]["alice"], [])

    def test_sound_obstruction_blocks_hearing(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.hearing(sound_obstruction=True)]}])
        self.assertEqual(result["observations_by_npc"]["alice"], [])

    def test_attention_and_timing_must_be_explicit(self):
        for field in ("attention_confirmed", "timing_overlap_confirmed"):
            claim = self.sight()
            claim[field] = None
            result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [claim]}])
            self.assertEqual(result["observations_by_npc"]["alice"], [])

    def test_no_distance_or_location_inference(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight()]}])
        self.assertIn("No geometric line-of-sight or distance calculation is performed.", result["limitations"])

    def test_duplicate_observer_records_are_rejected(self):
        with self.assertRaises(ValueError):
            resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": []}, {"npc_id": "alice", "claims": []}])

    def test_resolved_perception_can_be_applied_to_knowledge_engine(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight()]}])
        npc = {"npc_id": "alice"}
        apply_observation(npc, self.event, result["observations_by_npc"]["alice"])
        self.assertTrue(knowledge_access(npc, "A glass vase shattered")["can_reference"])

    def test_rejected_perception_never_reaches_knowledge_engine(self):
        result = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight(line_of_sight_clear=None)]}])
        npc = {"npc_id": "alice"}
        apply_observation(npc, self.event, result["observations_by_npc"]["alice"])
        self.assertFalse(knowledge_access(npc, "A glass vase shattered")["can_reference"])

    def test_invalid_confidence_and_secret_metadata_are_rejected(self):
        invalid_confidence = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight(confidence=2)]}])
        self.assertEqual(invalid_confidence["observations_by_npc"]["alice"], [])
        missing_secret_rules = resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [self.sight(is_secret=True)]}])
        self.assertEqual(missing_secret_rules["observations_by_npc"]["alice"], [])

    def test_invalid_event_or_claim_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_scene_perception({}, [])
        with self.assertRaises(ValueError):
            resolve_scene_perception(self.event, [{"npc_id": "alice", "claims": [{"modality": "sight"}]}])


if __name__ == "__main__":
    unittest.main()
