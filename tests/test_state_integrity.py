import unittest
from scripts.state_integrity import validate_npc_record, validate_inventory, validate_event_log, validate_action

class NPCBoundaryTests(unittest.TestCase):
    def test_source_free_secret_is_rejected(self):
        npc={"npc_id":"n1","knowledge":{"secrets":[{"claim":"secret","knowledge_type":"observed","source_event_id":"evt-1","acquisition_channel":"witnessed","is_secret":True,"disclosure_conditions":[]}]}}
        errors=validate_npc_record(npc)
        self.assertTrue(any("provenance" in e for e in errors))
        self.assertTrue(any("disclosure" in e for e in errors))
    def test_inference_requires_basis(self):
        npc={"npc_id":"n1","knowledge":{"beliefs":[{"claim":"guess","knowledge_type":"inferred","source_id":"evt-1","acquisition_channel":"inference"}]}}
        self.assertTrue(any("basis" in e for e in validate_npc_record(npc)))
    def test_knowledge_requires_acquisition_channel(self):
        npc={"npc_id":"n1","knowledge":{"confirmed":[{"claim":"saw it","knowledge_type":"observed","source_event_id":"evt-1"}]}}
        self.assertTrue(any("acquisition channel" in e for e in validate_npc_record(npc)))

    def test_invalid_knowledge_confidence_is_rejected(self):
        npc={"npc_id":"n1","knowledge":{"beliefs":[{"claim":"guess","knowledge_type":"belief","source_person_id":"p1","acquisition_channel":"heard","confidence":1.5}]}}
        self.assertTrue(any("confidence" in e for e in validate_npc_record(npc)))

    def test_overlapping_schedule_is_rejected(self):
        npc={"npc_id":"n1","schedule":[
          {"day_pattern":"Monday","start":"09:00","end":"10:00"},
          {"day_pattern":"Monday","start":"09:30","end":"10:30"}]}
        self.assertTrue(any("overlaps" in e for e in validate_npc_record(npc)))
    def test_non_overlapping_schedule_passes(self):
        npc={"npc_id":"n1","schedule":[
          {"day_pattern":"Monday","start":"09:00","end":"10:00"},
          {"day_pattern":"Monday","start":"10:00","end":"11:00"}]}
        self.assertEqual(validate_npc_record(npc),[])

class WorldInvariantTests(unittest.TestCase):
    def test_duplicate_or_negative_inventory_rejected(self):
        items=[{"item_id":"wand","quantity":1},{"item_id":"wand","quantity":-1}]
        errors=validate_inventory(items)
        self.assertTrue(any("duplicate" in e for e in errors))
        self.assertTrue(any("quantity" in e for e in errors))
    def test_boolean_and_nan_quantities_are_rejected(self):
        import math
        self.assertTrue(validate_inventory([{"item_id":"bool","quantity":True}]))
        self.assertTrue(validate_inventory([{"item_id":"nan","quantity":math.nan}]))
    def test_single_item_cannot_have_owner_and_location(self):
        self.assertTrue(validate_inventory([{"item_id":"book","holder_id":"npc","location_id":"library"}]))
    def test_duplicate_event_ids_rejected(self):
        self.assertTrue(validate_event_log([{"event_id":"e1"},{"event_id":"e1"}]))
    def test_boolean_duration_is_rejected(self):
        self.assertTrue(validate_action({"duration_minutes":True}))
    def test_action_duration_must_match_clock(self):
        action={"started_at":"1991-09-01T09:00:00","ended_at":"1991-09-01T09:30:00","duration_minutes":20,"outcome":"success","event_id":"e1"}
        self.assertTrue(any("does not match" in e for e in validate_action(action)))

if __name__=="__main__": unittest.main()
