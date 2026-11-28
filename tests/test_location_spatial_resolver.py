import json
import unittest
from pathlib import Path

from scripts.location_spatial_resolver import resolve_spatial_relations

ROOT = Path(__file__).resolve().parents[1]


class LocationSpatialResolverTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "database/location_spatial_relations.json").read_text(encoding="utf-8"))

    def test_1991_1992_only_returns_first_year_scene_evidence_plus_undated_supplement(self):
        result = resolve_spatial_relations(self.data, "1991-1992")
        ids = {item["relation"]["relation_id"] for item in result["relations"]}
        self.assertEqual(ids, {"SP-REL-001", "SP-REL-002", "SP-REL-003", "SP-REL-006", "SP-REL-009", "SP-REL-010", "SP-REL-011", "SP-REL-012", "SP-REL-013", "SP-REL-014", "SP-REL-015"})
        undated = next(x for x in result["relations"] if x["relation"]["relation_id"] == "SP-REL-006")
        self.assertEqual(undated["temporal_status"], "undated_source_not_year_confirmed")

    def test_1992_1993_does_not_receive_fourth_year_entrance_hall_routes(self):
        result = resolve_spatial_relations(self.data, "1992-1993")
        ids = {item["relation"]["relation_id"] for item in result["relations"]}
        self.assertIn("SP-REL-008", ids)
        self.assertNotIn("SP-REL-004", ids)
        self.assertNotIn("SP-REL-005", ids)

    def test_1994_1995_receives_fourth_year_scene_evidence(self):
        result = resolve_spatial_relations(self.data, "1994-1995")
        ids = {item["relation"]["relation_id"] for item in result["relations"]}
        self.assertTrue({"SP-REL-004", "SP-REL-005", "SP-REL-007"}.issubset(ids))
        self.assertNotIn("SP-REL-001", ids)

    def test_school_year_is_required(self):
        result = resolve_spatial_relations(self.data, None)
        self.assertEqual(result["status"], "school_year_required")
        self.assertEqual(result["relations"], [])

    def test_endpoint_filter_is_exact_and_directed(self):
        result = resolve_spatial_relations(self.data, "1994-1995", from_id="entrance_hall", to_id="kitchen_corridor")
        self.assertEqual([x["relation"]["relation_id"] for x in result["relations"]], ["SP-REL-004"])
        reverse = resolve_spatial_relations(self.data, "1994-1995", from_id="kitchen_corridor", to_id="entrance_hall")
        self.assertEqual(reverse["relations"], [])

    def test_resolver_never_creates_navigation_edges_or_authorizes_routes(self):
        result = resolve_spatial_relations(self.data, "1994-1995")
        self.assertEqual(result["navigation_edges_created"], 0)
        self.assertTrue(all(item["route_authorized"] is False for item in result["relations"]))


if __name__ == "__main__":
    unittest.main()
