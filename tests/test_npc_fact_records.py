import json
import unittest
from pathlib import Path


class NPCFactRecordTests(unittest.TestCase):
    def test_relationship_graph_has_valid_endpoints_and_evidence(self):
        root = Path(__file__).resolve().parents[1]
        roster = json.loads((root / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        registry = json.loads((root / "database/source_registry.json").read_text(encoding="utf-8"))
        graph = json.loads((root / "database/npc_relationship_reference.json").read_text(encoding="utf-8"))
        npc_ids = {x["npc_id"] for group in ("staff", "students") for x in roster[group]}
        group_ids = {x["group_id"] for x in graph["groups"]}
        source_ids = {x["source_id"] for x in registry["records"]}
        endpoints = npc_ids | group_ids | {"gryffindor", "ravenclaw", "slytherin", "hufflepuff"}
        self.assertGreaterEqual(len(graph["edges"]), 8)
        for edge in graph["edges"]:
            self.assertIn(edge["from_id"], endpoints, edge["edge_id"])
            self.assertIn(edge["to_id"], endpoints, edge["edge_id"])
            self.assertTrue(set(edge["source_ids"]).issubset(source_ids), edge["edge_id"])
            self.assertIn("evidence", edge)
            self.assertNotIn("trust", edge)
            self.assertNotIn("romantic_interest", edge)

    def test_fact_records_have_valid_npc_and_source_references(self):
        root = Path(__file__).resolve().parents[1]
        roster = json.loads((root / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        registry = json.loads((root / "database/source_registry.json").read_text(encoding="utf-8"))
        facts = json.loads((root / "database/npc_fact_records.json").read_text(encoding="utf-8"))
        npc_ids = {x["npc_id"] for group in ("staff", "students") for x in roster[group]}
        source_ids = {x["source_id"] for x in registry["records"]}
        self.assertGreaterEqual(len(facts["records"]), 20)
        for fact in facts["records"]:
            self.assertIn(fact["npc_id"], npc_ids, fact["fact_id"])
            self.assertTrue(fact["source_ids"], fact["fact_id"])
            self.assertTrue(set(fact["source_ids"]).issubset(source_ids), fact["fact_id"])
            self.assertTrue(fact.get("time_scope"), fact["fact_id"])
            self.assertTrue(fact.get("narrative_use"), fact["fact_id"])


if __name__ == "__main__":
    unittest.main()
