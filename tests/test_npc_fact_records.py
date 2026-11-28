import json
import unittest
from pathlib import Path


class NPCFactRecordTests(unittest.TestCase):
    def test_relationship_graph_has_valid_endpoints_and_evidence(self):\n        root = Path(__file__).resolve().parents[1]\n        roster = json.loads((root / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))\n        registry = json.loads((root / "database/source_registry.json").read_text(encoding="utf-8"))\n        graph = json.loads((root / "database/npc_relationship_reference.json").read_text(encoding="utf-8"))\n        npc_ids = {x["npc_id"] for group in ("staff", "students") for x in roster[group]}\n        group_ids = {x["group_id"] for x in graph["groups"]}\n        source_ids = {x["source_id"] for x in registry["records"]}\n        endpoints = npc_ids | group_ids | {"gryffindor", "ravenclaw", "slytherin", "hufflepuff"}\n        self.assertGreaterEqual(len(graph["edges"]), 8)\n        for edge in graph["edges"]:\n            self.assertIn(edge["from_id"], endpoints, edge["edge_id"])\n            self.assertIn(edge["to_id"], endpoints, edge["edge_id"])\n            self.assertTrue(set(edge["source_ids"]).issubset(source_ids), edge["edge_id"])\n            self.assertIn("evidence", edge)\n            self.assertNotIn("trust", edge)\n            self.assertNotIn("romantic_interest", edge)\n\n    def test_fact_records_have_valid_npc_and_source_references(self):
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
