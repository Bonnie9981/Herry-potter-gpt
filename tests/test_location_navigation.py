import unittest

from scripts.location_navigation import audit_location_graph, find_route


class LocationNavigationTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "locations": [
                {"location_id": "entrance", "connections": [
                    {"target_id": "hall", "duration_minutes": 3, "status": "simulation_rule", "source_ids": ["SRC-TEST-ROUTE"], "edge_id": "e1", "duration_source_status": "simulation_rule", "duration_note": "synthetic test duration"}
                ]},
                {"location_id": "hall", "connections": [
                    {"target_id": "library", "duration_minutes": 4, "status": "simulation_rule", "source_ids": ["SRC-TEST-ROUTE"], "edge_id": "e2", "duration_source_status": "simulation_rule", "duration_note": "synthetic test duration"},
                    {"target_id": "library", "duration_minutes": 9, "status": "simulation_rule", "source_ids": ["SRC-TEST-ROUTE"], "edge_id": "e3", "duration_source_status": "simulation_rule", "duration_note": "synthetic test duration"}
                ]},
                {"location_id": "library", "connections": []},
                {"location_id": "tower", "connections": []},
            ]
        }

    def test_finds_lowest_time_route(self):
        result = find_route(self.data, "entrance", "library")
        self.assertEqual(result["status"], "route_found")
        self.assertEqual(result["route"], ["entrance", "hall", "library"])
        self.assertEqual(result["total_minutes"], 7)

    def test_graph_is_directed_no_implicit_reverse(self):
        result = find_route(self.data, "library", "entrance")
        self.assertEqual(result["status"], "no_verified_route")

    def test_shared_spatial_group_does_not_create_route(self):
        data = {"locations": [
            {"location_id": "a", "spatial_group_id": "castle", "connections": []},
            {"location_id": "b", "spatial_group_id": "castle", "connections": []},
        ]}
        self.assertEqual(find_route(data, "a", "b")["status"], "no_verified_route")

    def test_edge_without_provenance_is_rejected(self):
        self.data["locations"][0]["connections"][0]["source_ids"] = []
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_unknown_or_untrusted_edges_are_ignored(self):
        self.data["locations"][0]["connections"][0]["status"] = "unverified"
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_moving_staircase_requires_alignment(self):
        edge = dict(self.data["locations"][0]["connections"][0], is_moving_staircase=True, movement_state="unknown")
        self.data["locations"][0]["connections"] = [edge]
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_closed_edge_is_not_used(self):
        edge = dict(self.data["locations"][0]["connections"][0], closed=True)
        self.data["locations"][0]["connections"] = [edge]
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_access_gate_requires_confirmation(self):
        edge = dict(self.data["locations"][0]["connections"][0], requires_access=True, access_granted=False)
        self.data["locations"][0]["connections"] = [edge]
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_verified_edges_require_source_ids(self):
        edge = dict(self.data["locations"][0]["connections"][0], status="verified", source_ids=[])
        self.data["locations"][0]["connections"] = [edge]
        self.assertEqual(find_route(self.data, "entrance", "library")["status"], "no_verified_route")

    def test_unknown_location_and_same_location(self):
        self.assertEqual(find_route(self.data, "missing", "library")["status"], "unknown_location")
        self.assertEqual(find_route(self.data, "library", "library")["status"], "already_there")

    def test_actual_hogwarts_index_has_no_invented_routes(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        audit = audit_location_graph(actual)
        self.assertEqual(audit["location_count"], 48)
        self.assertEqual(audit["edge_count"], 9)
        self.assertEqual(audit["usable_edge_count"], 0)
        self.assertFalse(audit["route_graph_ready"])
        self.assertEqual(len(audit["warnings"]), 9)

    def test_date_scoped_ps7_route_is_available_only_on_1991_09_01(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        result = find_route(actual, "entrance_hall", "great_hall", simulation_date="1991-09-01")
        self.assertEqual(result["status"], "route_found")
        self.assertEqual(result["route"], ["entrance_hall", "first_year_waiting_chamber", "great_hall"])
        self.assertEqual(result["total_minutes"], 2)
        self.assertEqual(result["simulation_date"], "1991-09-01")

    def test_great_hall_to_gryffindor_tower_requires_password_and_follows_ps7_scene(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        result = find_route(actual, "great_hall", "gryffindor_tower", simulation_date="1991-09-01")
        self.assertEqual(result["status"], "route_found")
        self.assertEqual(result["route"], ["great_hall", "gryffindor_portrait_entrance", "gryffindor_tower"])
        self.assertEqual(result["total_minutes"], 11)

    def test_complete_ps7_arrival_sequence_to_gryffindor_tower(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        result = find_route(actual, "black_lake_boat_shore", "gryffindor_tower", simulation_date="1991-09-01")
        self.assertEqual(result["status"], "route_found")
        self.assertEqual(result["total_minutes"], 23)
        self.assertEqual(result["route"][-1], "gryffindor_tower")

    def test_date_scoped_route_is_not_available_without_date_or_on_another_date(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        self.assertEqual(find_route(actual, "entrance_hall", "great_hall")["status"], "no_verified_route")
        self.assertEqual(find_route(actual, "entrance_hall", "great_hall", simulation_date="1991-09-02")["status"], "no_verified_route")

    def test_date_scoped_graph_audit_requires_matching_date(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        generic = audit_location_graph(actual)
        dated = audit_location_graph(actual, simulation_date="1991-09-01")
        self.assertEqual(generic["usable_edge_count"], 0)
        self.assertEqual(dated["usable_edge_count"], 9)
        self.assertTrue(dated["route_graph_ready"])

    def test_date_scoped_simulation_duration_requires_explicit_note(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        entrance = next(x for x in actual["locations"] if x["location_id"] == "entrance_hall")
        edge = entrance["connections"][0]
        edge.pop("duration_note")
        self.assertEqual(find_route(actual, "entrance_hall", "great_hall", simulation_date="1991-09-01")["status"], "no_verified_route")

    def test_invalid_simulation_date_does_not_enable_scoped_edge(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        actual = json.loads((root / "database/locations.json").read_text(encoding="utf-8"))
        self.assertEqual(find_route(actual, "entrance_hall", "great_hall", simulation_date="not-a-date")["status"], "no_verified_route")

    def test_graph_audit_reports_unusable_edges(self):
        audit = audit_location_graph(self.data)
        self.assertEqual(audit["location_count"], 4)
        self.assertEqual(audit["edge_count"], 3)
        self.assertTrue(audit["route_graph_ready"])


if __name__ == "__main__":
    unittest.main()
