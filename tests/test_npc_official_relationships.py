import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class NPCOfficialRelationshipTests(unittest.TestCase):
    def test_official_friendships_are_source_backed_and_time_unresolved(self):
        data = json.loads((ROOT / "database/npc_relationship_reference.json").read_text(encoding="utf-8"))
        registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
        source_types = {row["source_id"]: row["source_type"] for row in registry["records"]}
        edges = {row["edge_id"]: row for row in data["edges"]}
        expected = {
            "REL-014": ("seamus_finnigan", "dean_thomas", "SRC-WW-SEAMUS-FACTFILE"),
            "REL-015": ("alicia_spinnet", "katie_bell", "SRC-WW-ALICIA-FACTFILE"),
            "REL-016": ("alicia_spinnet", "angelina_johnson", "SRC-WW-ALICIA-FACTFILE"),
            "REL-017": ("alicia_spinnet", "oliver_wood", "SRC-WW-ALICIA-FACTFILE"),
        }
        for edge_id, (from_id, to_id, source_id) in expected.items():
            edge = edges[edge_id]
            self.assertEqual(edge["from_id"], from_id)
            self.assertEqual(edge["to_id"], to_id)
            self.assertIn(source_id, edge["source_ids"])
            self.assertEqual(source_types[source_id], "official_supplement")
            self.assertEqual(edge["time_scope"], "undated_series_reference")

    def test_quidditch_group_keeps_partial_roster_and_attaches_official_sources(self):
        data = json.loads((ROOT / "database/npc_relationship_reference.json").read_text(encoding="utf-8"))
        group = next(row for row in data["groups"] if row["group_id"] == "gryffindor_quidditch_1991")
        self.assertEqual(group["group_type"], "sports_team_partial_roster")
        self.assertIn("SRC-WW-ANGELINA-FACTFILE", group["source_ids"])
        self.assertIn("SRC-WW-ALICIA-FACTFILE", group["source_ids"])
        self.assertIn("SRC-WW-KATIE-FACTFILE", group["source_ids"])
        self.assertIn("SRC-WW-OLIVER-FACTFILE", group["source_ids"])
        self.assertIn("SRC-WW-FRED-FACTFILE", group["source_ids"])
        self.assertIn("SRC-WW-GEORGE-FACTFILE", group["source_ids"])

    def test_official_public_relations_do_not_create_sim_relationship_scores(self):
        data = json.loads((ROOT / "database/npc_relationship_reference.json").read_text(encoding="utf-8"))
        for edge in data["edges"]:
            if edge["edge_id"] in {"REL-014", "REL-015", "REL-016", "REL-017"}:
                self.assertNotIn("trust", edge)
                self.assertNotIn("closeness", edge)
                self.assertNotIn("romantic_interest", edge)


if __name__ == "__main__":
    unittest.main()
