import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class MagicCatalogueTests(unittest.TestCase):
    def test_spell_catalogue_ids_and_sources_are_unique_and_resolvable(self):
        spells=json.loads((ROOT/"database/spell_catalogue.json").read_text(encoding="utf-8"))["spells"]
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        source_ids={x["source_id"] for x in registry["records"]}
        ids=[x["spell_id"] for x in spells]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertGreaterEqual(len(spells),50)
        for item in spells:
            self.assertTrue(item["source_ids"])
            self.assertTrue(set(item["source_ids"]) <= source_ids)
            self.assertIn(item["verification_status"],{"partially_verified","unverified"})
    def test_potion_catalogue_does_not_invent_recipes(self):
        data=json.loads((ROOT/"database/potion_catalogue.json").read_text(encoding="utf-8"))
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        source_ids={x["source_id"] for x in registry["records"]}
        ids=[x["potion_id"] for x in data["potions"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertGreaterEqual(len(data["potions"]),15)
        for item in data["potions"]:
            self.assertFalse(item["recipe_known"])
            self.assertEqual(item["ingredients"],[])
            self.assertEqual(item["method_steps"],[])
            self.assertTrue(set(item["source_ids"]) <= source_ids)
        self.assertTrue(data["open_questions"])

if __name__=="__main__": unittest.main()
