import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class NPCOfficialSupplementTests(unittest.TestCase):
    def test_official_character_fact_files_are_attached_to_matching_profiles(self):
        profiles = json.loads((ROOT / "database/npc_reference_profiles.json").read_text(encoding="utf-8"))["profiles"]
        registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
        sources = {row["source_id"]: row for row in registry["records"]}
        expected = {
            "albus_dumbledore": "SRC-WW-DUMBLEDORE-FACTFILE",
            "severus_snape": "SRC-WW-SNAPE-FACTFILE",
            "rubeus_hagrid": "SRC-WW-HAGRID-FACTFILE",
            "harry_potter": "SRC-WW-HARRY-FACTFILE",
            "ron_weasley": "SRC-WW-RON-FACTFILE",
            "hermione_granger": "SRC-WW-HERMIONE-FACTFILE",
            "neville_longbottom": "SRC-WW-NEVILLE-FACTFILE",
            "draco_malfoy": "SRC-WW-DRACO-FACTFILE",
            "fred_weasley": "SRC-WW-FRED-FACTFILE",
            "george_weasley": "SRC-WW-GEORGE-FACTFILE",
            "percy_weasley": "SRC-WW-PERCY-FACTFILE",
            "oliver_wood": "SRC-WW-OLIVER-FACTFILE",

            "minerva_mcgonagall": "SRC-WW-MCGONAGALL-FACTFILE",
            "filius_flitwick": "SRC-WW-FLITWICK-FACTFILE",
            "pomona_sprout": "SRC-WW-SPROUT-FACTFILE",
            "quirinus_quirrell": "SRC-WW-QUIRRELL-FACTFILE",
            "argus_filch": "SRC-WW-FILCH-FACTFILE",
            "sybill_trelawney": "SRC-WW-TRELAWNEY-FACTFILE",
            "rolanda_hooch": "SRC-WW-HOOCH-FACTFILE",
            "poppy_pomfrey": "SRC-WW-POMFREY-FACTFILE",
            "cuthbert_binns": "SRC-WW-BINNS-FACTFILE",

            "seamus_finnigan": "SRC-WW-SEAMUS-FACTFILE",
            "dean_thomas": "SRC-WW-DEAN-FACTFILE",
            "ernie_macmillan": "SRC-WW-ERNIE-FACTFILE",
            "hannah_abbott": "SRC-WW-HANNAH-FACTFILE",
            "alicia_spinnet": "SRC-WW-ALICIA-FACTFILE",
            "katie_bell": "SRC-WW-KATIE-FACTFILE",
            "angelina_johnson": "SRC-WW-ANGELINA-FACTFILE",
            "lee_jordan": "SRC-WW-LEE-FACTFILE",
            "cedric_diggory": "SRC-WW-CEDRIC-FACTFILE",
        }
        by_id = {row["npc_id"]: row for row in profiles}
        self.assertEqual(len(profiles), 40)
        roster = json.loads((ROOT / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        roster_people = {row["npc_id"]: row for group in ("staff", "students") for row in roster[group]}
        for npc_id, source_id in expected.items():
            profile = by_id[npc_id]
            self.assertIn(source_id, profile["source_ids"])
            self.assertIn(source_id, roster_people[npc_id]["source_ids"])
            evidence = profile["official_supplement_evidence"][0]
            self.assertEqual(evidence["source_id"], source_id)
            self.assertIn("not a primary novel chapter locator", evidence["use_limit"])
            self.assertEqual(sources[source_id]["source_type"], "official_supplement")
            self.assertTrue(sources[source_id]["url"].startswith("https://www.harrypotter.com/"))

    def test_official_factfiles_do_not_create_private_1991_state(self):
        profiles = json.loads((ROOT / "database/npc_reference_profiles.json").read_text(encoding="utf-8"))["profiles"]
        for profile in profiles:
            for evidence in profile.get("official_supplement_evidence", []):
                self.assertIn("does not establish 1991-1992 current location", evidence["use_limit"])
            self.assertNotIn("current_location", profile)


if __name__ == "__main__":
    unittest.main()
