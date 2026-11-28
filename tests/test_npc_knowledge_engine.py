import unittest

from scripts.npc_knowledge import apply_observation, deliver_report, knowledge_access
from scripts.state_integrity import validate_npc_record


class NPCKnowledgeEngineTests(unittest.TestCase):
    def setUp(self):
        self.event = {"event_id": "EVT-TEST-01", "world_datetime": "1991-09-01T10:00:00"}
        self.alice = {"npc_id": "alice", "knowledge": {"confirmed": [], "beliefs": [], "witnessed_events": [], "heard_information": [], "secrets": []}}
        self.bob = {"npc_id": "bob", "knowledge": {"confirmed": [], "beliefs": [], "witnessed_events": [], "heard_information": [], "secrets": []}}
        self.cara = {"npc_id": "cara", "knowledge": {"confirmed": [], "beliefs": [], "witnessed_events": [], "heard_information": [], "secrets": []}}

    def test_only_explicit_observer_receives_event_detail(self):
        apply_observation(self.alice, self.event, [{"claim": "Alice saw the broken window"}])
        self.assertTrue(knowledge_access(self.alice, "Alice saw the broken window")["can_reference"])
        self.assertFalse(knowledge_access(self.bob, "Alice saw the broken window")["can_reference"])

    def test_observation_retains_event_provenance(self):
        item = apply_observation(self.alice, self.event, [{"claim": "A red scarf was on the floor"}])[0]
        self.assertEqual(item["source_event_id"], self.event["event_id"])
        self.assertEqual(item["acquisition_channel"], "direct_observation")
        self.assertEqual(validate_npc_record(self.alice), [])

    def test_event_participant_does_not_receive_unlisted_observations(self):
        self.event["participants"] = ["alice", "bob"]
        apply_observation(self.alice, self.event, [{"claim": "A whispered password"}])
        self.assertFalse(knowledge_access(self.bob, "A whispered password")["can_reference"])

    def test_report_requires_sender_to_possess_claim(self):
        with self.assertRaises(PermissionError):
            deliver_report(self.alice, self.bob, "unheard rumour", self.event)

    def test_report_is_hearsay_not_confirmed_knowledge(self):
        apply_observation(self.alice, self.event, [{"claim": "A red scarf was on the floor"}])
        report = deliver_report(self.alice, self.bob, "A red scarf was on the floor", {"event_id": "EVT-TEST-02", "world_datetime": "1991-09-01T10:05:00"})
        access = knowledge_access(self.bob, report["claim"])
        self.assertEqual(access["epistemic_status"], "hearsay")
        self.assertTrue(access["attribution_required"])
        self.assertFalse(any(x.get("claim") == report["claim"] for x in self.bob["knowledge"]["confirmed"]))
        self.assertEqual(validate_npc_record(self.bob), [])

    def test_secret_cannot_be_reported_without_authorization(self):
        apply_observation(self.alice, self.event, [{"claim": "A sealed letter contains a secret", "is_secret": True, "disclosure_conditions": ["explicit_permission"]}])
        with self.assertRaises(PermissionError):
            deliver_report(self.alice, self.bob, "A sealed letter contains a secret", self.event)

    def test_authorized_secret_report_is_recipient_scoped(self):
        apply_observation(self.alice, self.event, [{"claim": "A sealed letter contains a secret", "is_secret": True, "disclosure_conditions": ["explicit_permission"]}])
        report = deliver_report(self.alice, self.bob, "A sealed letter contains a secret", {"event_id": "EVT-TEST-03"}, authorized_secret_disclosure=True)
        self.assertTrue(report["is_secret"])
        self.assertEqual(report["disclosure_scope"], "recipient_only")
        self.assertFalse(knowledge_access(self.cara, report["claim"])["can_reference"])
        self.assertEqual(validate_npc_record(self.bob), [])

    def test_reports_do_not_propagate_transitively(self):
        apply_observation(self.alice, self.event, [{"claim": "A red scarf was on the floor"}])
        deliver_report(self.alice, self.bob, "A red scarf was on the floor", {"event_id": "EVT-TEST-04"})
        self.assertTrue(knowledge_access(self.bob, "A red scarf was on the floor")["can_reference"])
        self.assertFalse(knowledge_access(self.cara, "A red scarf was on the floor")["can_reference"])

    def test_observation_requires_explicit_secret_disclosure_conditions(self):
        with self.assertRaises(ValueError):
            apply_observation(self.alice, self.event, [{"claim": "A hidden fact", "is_secret": True}])


if __name__ == "__main__":
    unittest.main()
