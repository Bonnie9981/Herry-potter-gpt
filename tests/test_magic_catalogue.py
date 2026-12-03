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
            self.assertEqual(item["method_steps"],[])
            if item["ingredients"]:
                self.assertIsInstance(item.get("source_locator"), dict)
                self.assertIn(item["recipe_status"], {"partial_materials_and_operations_only", "partial_components_only"})
            self.assertTrue(set(item["source_ids"]) <= source_ids)
        self.assertTrue(data["open_questions"])

    def test_cure_for_boils_contains_only_explicitly_named_materials_and_operations(self):
        data=json.loads((ROOT/"database/potion_catalogue.json").read_text(encoding="utf-8"))
        item=next(x for x in data["potions"] if x["potion_id"]=="cure-for-boils")
        self.assertEqual(set(item["ingredients"]), {"dried nettles", "snake fangs", "horned slugs", "porcupine quills"})
        self.assertIn("weigh dried nettles", item["observed_operations"])
        self.assertIn("Take the cauldron off the fire before adding porcupine quills.", item["sequence_constraints"])
        self.assertFalse(item["recipe_known"])
        self.assertEqual(item["method_steps"], [])

    def test_draught_of_living_death_only_has_two_named_components(self):
        data=json.loads((ROOT/"database/potion_catalogue.json").read_text(encoding="utf-8"))
        item=next(x for x in data["potions"] if x["potion_id"]=="draught-of-living-death")
        self.assertEqual(item["ingredients"], ["powdered root of asphodel", "infusion of wormwood"])
        self.assertFalse(item["recipe_known"])
        self.assertEqual(item["method_steps"], [])

    def test_potion_primary_locators_are_registered_book_sources(self):
        data=json.loads((ROOT/"database/potion_catalogue.json").read_text(encoding="utf-8"))
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        source_types={x["source_id"]:x["source_type"] for x in registry["records"]}
        located=[x for x in data["potions"] if x.get("source_locator")]
        self.assertEqual({item["potion_id"] for item in located}, {"cure-for-boils", "draught-of-living-death"})
        self.assertEqual(len(located), 2)
        for item in located:
            self.assertEqual(source_types[item["primary_source_id"]], "book_primary_source")
            self.assertGreater(item["source_locator"]["chapter"], 0)
            self.assertEqual(item["source_locator"]["inspection_status"], "primary_text_inspected")
            self.assertIn("not an authorized publisher-hosted edition", item["source_locator"]["inspection_limitations"])

    def test_potion_system_preserves_partial_recipe_contract(self):
        system=json.loads((ROOT/"database/potion_system.json").read_text(encoding="utf-8"))
        contract=system["partial_recipe_contract"]
        self.assertIn("complete ingredient list", contract["known_components_only"])
        self.assertIn("Keep method_steps empty", contract["method_steps"])

    def test_first_year_lesson_catalogue_links_to_primary_magic_entries(self):
        lessons=json.loads((ROOT/"database/lesson_catalogue_1991-1992.json").read_text(encoding="utf-8"))
        spells=json.loads((ROOT/"database/spell_catalogue.json").read_text(encoding="utf-8"))["spells"]
        potions=json.loads((ROOT/"database/potion_catalogue.json").read_text(encoding="utf-8"))["potions"]
        spell_ids={x["spell_id"] for x in spells}
        potion_ids={x["potion_id"] for x in potions}
        charms=next(x for x in lessons["subjects"] if x["subject_id"]=="charms")
        potions_subject=next(x for x in lessons["subjects"] if x["subject_id"]=="potions")
        self.assertEqual(charms["primary_text_lesson_evidence"][0]["entity_id"], "wingardium-leviosa")
        self.assertIn(charms["primary_text_lesson_evidence"][0]["entity_id"], spell_ids)
        self.assertIn("cure-for-boils", {x["entity_id"] for x in potions_subject["primary_text_lesson_evidence"]})
        self.assertTrue(all(x["entity_id"] in potion_ids for x in potions_subject["primary_text_lesson_evidence"]))

    def test_primary_spell_locators_are_registered_book_sources(self):
        spells=json.loads((ROOT/"database/spell_catalogue.json").read_text(encoding="utf-8"))["spells"]
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        source_types={x["source_id"]:x["source_type"] for x in registry["records"]}
        located=[x for x in spells if x.get("source_locator")]
        self.assertGreaterEqual(len(located), 2)
        for item in located:
            self.assertEqual(source_types[item["primary_source_id"]], "book_primary_source")
            self.assertGreater(item["source_locator"]["chapter"], 0)
            self.assertEqual(item["source_locator"]["inspection_status"], "primary_text_inspected")


    def test_official_spell_supplements_are_registered_without_becoming_primary_locators(self):
        spells=json.loads((ROOT/"database/spell_catalogue.json").read_text(encoding="utf-8"))["spells"]
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        source_records={x["source_id"]:x for x in registry["records"]}
        expected={
            "accio", "riddikulus", "lumos", "nox",
            "expecto-patronum", "protego", "wingardium-leviosa", "finite-incantatem"
        }
        indexed={x["spell_id"]:x for x in spells}
        self.assertTrue(expected <= set(indexed))
        for spell_id in expected:
            item=indexed[spell_id]
            self.assertTrue(item["official_supplement_evidence"])
            for evidence in item["official_supplement_evidence"]:
                source_id=evidence["source_id"]
                self.assertIn(source_id, item["source_ids"])
                self.assertEqual(source_records[source_id]["source_type"], "official_supplement")
                self.assertTrue(source_records[source_id]["url"].startswith("https://www.harrypotter.com/"))
                self.assertIn("not a primary novel chapter locator", evidence["use_limit"])
        # Official book-appearance lists must not be mistaken for when a character learned a spell.
        self.assertNotIn("learned_year", indexed["accio"])
        self.assertNotIn("learned_year", indexed["riddikulus"])

if __name__=="__main__": unittest.main()
