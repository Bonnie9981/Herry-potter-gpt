import json
import unittest
from pathlib import Path

from scripts.validate_location_spatial_relations import validate

ROOT = Path(__file__).resolve().parents[1]


class LocationSpatialRelationsTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "database/location_spatial_relations.json").read_text(encoding="utf-8"))
        self.locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
        self.registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))

    def test_all_spatial_relations_validate(self):
        self.assertEqual(validate(self.data, self.locations, self.registry), [])
        self.assertEqual(len(self.data["records"]), 10)

    def test_later_year_route_clue_keeps_fourth_year_scope(self):
        row = next(x for x in self.data["records"] if x["relation_id"] == "SP-REL-004")
        self.assertEqual(row["applicable_school_years"], ["1994-1995"])
        self.assertFalse(row["route_authorized"])

    def test_no_travel_time_or_coordinates_are_invented(self):
        row = self.data["records"][0]
        row["travel_time_minutes"] = 2
        row["coordinates"] = {"x": 1, "y": 2}
        errors = validate({"records": [row]}, self.locations, self.registry)
        self.assertTrue(any("cannot invent travel time" in x for x in errors))
        self.assertTrue(any("cannot invent coordinates" in x for x in errors))

    def test_spatial_relation_cannot_authorize_navigation(self):
        row = self.data["records"][0]
        row["route_authorized"] = True
        self.assertTrue(any("must not authorize navigation" in x for x in validate({"records": [row]}, self.locations, self.registry)))

    def test_unknown_endpoint_is_rejected(self):
        row = self.data["records"][0]
        row["to_id"] = "unknown_room"
        self.assertTrue(any("unresolved spatial relation endpoint" in x for x in validate({"records": [row]}, self.locations, self.registry)))

    def test_unknown_source_is_rejected(self):
        row = self.data["records"][0]
        row["source_ids"] = ["SRC-DOES-NOT-EXIST"]
        self.assertTrue(any("unresolved source_ids" in x for x in validate({"records": [row]}, self.locations, self.registry)))

    def test_gryffindor_portrait_entry_declares_password_gate(self):
        row = next(x for x in self.data["records"] if x["relation_id"] == "SP-REL-010")
        self.assertEqual(row["relation_type"], "doorway_entry_via_password")
        self.assertTrue(row["access_controlled"])
        self.assertEqual(row["access_method"], "portrait_password")

    def test_password_doorway_requires_access_metadata(self):
        row = next(x for x in self.data["records"] if x["relation_id"] == "SP-REL-010")
        row["access_controlled"] = False
        self.assertTrue(any("must declare its access gate" in x for x in validate({"records": [row]}, self.locations, self.registry)))

    def test_hufflepuff_shared_corridor_requires_authorial_source(self):
        row = next(x for x in self.data["records"] if x["relation_id"] == "SP-REL-006")
        row["source_ids"] = ["SRC-BOOK-GOBLET-OF-FIRE"]
        self.assertTrue(any("requires an authorial/official supplement" in x for x in validate({"records": [row]}, self.locations, self.registry)))


if __name__ == "__main__":
    unittest.main()
