import json
import unittest
from pathlib import Path


class NPCFactRecordTests(unittest.TestCase):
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
