import json
import unittest
from pathlib import Path

from scripts.validate_location_routes import validate

ROOT = Path(__file__).resolve().parents[1]


class LocationRouteEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
        self.spatial = json.loads((ROOT / "database/location_spatial_relations.json").read_text(encoding="utf-8"))
        self.registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))

    def test_all_navigation_edges_match_primary_scene_relations(self):
        self.assertEqual(validate(self.locations, self.spatial, self.registry), [])
        self.assertEqual(sum(len(x["connections"]) for x in self.locations["locations"]), 9)

    def test_edge_must_reference_matching_relation_direction(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        entrance["connections"][0]["evidence_relation_id"] = "SP-REL-002"
        self.assertTrue(any("direction/endpoints do not match" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_edge_cannot_exceed_evidence_school_year_scope(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        entrance["connections"][0]["valid_school_years"] = ["1994-1995"]
        self.assertTrue(any("scope exceeds" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_undated_authorial_supplement_cannot_authorize_route(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        entrance["connections"][0]["evidence_relation_id"] = "SP-REL-006"
        entrance["connections"][0]["target_id"] = "hufflepuff_basement"
        self.assertTrue(any("undated spatial evidence cannot authorize" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_simulation_rule_requires_explicit_duration_provenance(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        entrance["connections"][0].pop("duration_note")
        self.assertTrue(any("simulation duration requires" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_simulation_rule_requires_simulator_route_source(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        entrance["connections"][0]["source_ids"] = ["SRC-BOOK-PHILOSOPHERS-STONE"]
        self.assertTrue(any("must cite simulator route rules" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_password_entry_requires_scene_scoped_access_grant(self):
        portrait = next(x for x in self.locations["locations"] if x["location_id"] == "gryffindor_portrait_entrance")
        portrait["connections"][0]["access_granted"] = False
        self.assertTrue(any("explicit scene-scoped access grant" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_access_grant_requires_password_relation(self):
        portrait = next(x for x in self.locations["locations"] if x["location_id"] == "gryffindor_portrait_entrance")
        portrait["connections"][0]["evidence_relation_id"] = "SP-REL-009"
        self.assertTrue(any("access grant is not supported" in x for x in validate(self.locations, self.spatial, self.registry)))

    def test_duplicate_edge_ids_are_rejected(self):
        entrance = next(x for x in self.locations["locations"] if x["location_id"] == "entrance_hall")
        chamber = next(x for x in self.locations["locations"] if x["location_id"] == "first_year_waiting_chamber")
        chamber["connections"].append(dict(entrance["connections"][0]))
        self.assertTrue(any("duplicate edge_id" in x for x in validate(self.locations, self.spatial, self.registry)))


if __name__ == "__main__":
    unittest.main()
