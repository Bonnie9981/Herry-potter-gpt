import unittest

from scripts.build_npc_reference_index import build_index\nimport json\nfrom pathlib import Path


class NPCReferenceIndexTests(unittest.TestCase):
    def test_reference_profiles_match_roster_and_are_not_active_states(self):\n        root = Path(__file__).resolve().parents[1]\n        roster = json.loads((root / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))\n        profiles = json.loads((root / "database/npc_reference_profiles.json").read_text(encoding="utf-8"))\n        roster_ids = {x["npc_id"] for group in ("staff", "students") for x in roster[group]}\n        profile_ids = {x["npc_id"] for x in profiles["profiles"]}\n        self.assertEqual(roster_ids, profile_ids)\n        self.assertEqual(profiles["summary"]["total"], 40)\n        self.assertEqual(profiles["summary"]["active_states"], 0)\n        self.assertTrue(all(not x["active_state_created"] for x in profiles["profiles"]))\n\n    def test_every_roster_entry_has_a_project_source_locator(self):
        result = build_index()
        self.assertEqual(result["summary"]["total_npcs"], 40)
        self.assertEqual(result["summary"]["unresolved_npcs"], 0)
        for entry in result["entries"]:
            self.assertTrue(entry["locators"], entry["npc_id"])
            self.assertTrue(all(locator["line"] > 0 for locator in entry["locators"]))


if __name__ == "__main__":
    unittest.main()
