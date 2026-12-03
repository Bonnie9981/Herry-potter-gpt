import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class WorldDataIntegrityTests(unittest.TestCase):
    def test_location_names_are_preserved_and_graph_fields_exist(self):
        data=json.loads((ROOT/"database/locations.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["locations"]),29)
        ids={x["location_id"] for x in data["locations"]}
        for location in data["locations"]:
            for key in ("parent_id","level","zone_type","connections",
                        "travel_time_estimate_minutes","access_rules","source_ids"):
                self.assertIn(key,location)
            for edge in location["connections"]:
                target=edge if isinstance(edge,str) else edge["target_id"]
                self.assertIn(target,ids)
        # Grouping follows source document sections; it is not a route or floor map.
        groups=data["spatial_groups"]
        self.assertIn("castle_public_spaces",groups)
        self.assertIn("hogwarts_grounds",groups)
        self.assertTrue(all(x["spatial_group_id"] in groups for x in data["locations"]))
        recovered=next(x for x in data["locations"] if x["location_id"]=="common_room")
        self.assertEqual(recovered["spatial_group_id"],"recovered_unclassified")
        edges = [edge for location in data["locations"] for edge in location["connections"]]
        self.assertEqual(len(edges), 9)
        self.assertEqual({edge["valid_dates"][0] for edge in edges}, {"1991-09-01"})
        self.assertTrue(all(edge["duration_source_status"] == "simulation_rule" and edge["duration_note"] for edge in edges))
        self.assertTrue(all(edge["status"] == "simulation_rule" for edge in edges))
        self.assertTrue(all(x["travel_time_estimate_minutes"] is None for x in data["locations"]))
    def test_npc_template_has_provenance_templates(self):
        data=json.loads((ROOT/"database/entity_templates.json").read_text(encoding="utf-8"))
        npc=data["npc_entry"]
        for key in ("knowledge_item_template","memory_entry_template","schedule_entry_template"):
            self.assertTrue(npc[key])
        self.assertTrue(any("來源" in rule for rule in npc["rules"]))
    def test_world_clock_does_not_claim_canon_precision(self):
        world=json.loads((ROOT/"database/world.json").read_text(encoding="utf-8"))
        model=world["clock_model"]
        self.assertTrue(model["no_canon_claim"])
        self.assertEqual(model["calendar_source_status"],"simulation_framework_only")

if __name__=="__main__": unittest.main()
