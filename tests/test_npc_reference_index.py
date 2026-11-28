import unittest

from scripts.build_npc_reference_index import build_index


class NPCReferenceIndexTests(unittest.TestCase):
    def test_every_roster_entry_has_a_project_source_locator(self):
        result = build_index()
        self.assertEqual(result["summary"]["total_npcs"], 40)
        self.assertEqual(result["summary"]["unresolved_npcs"], 0)
        for entry in result["entries"]:
            self.assertTrue(entry["locators"], entry["npc_id"])
            self.assertTrue(all(locator["line"] > 0 for locator in entry["locators"]))


if __name__ == "__main__":
    unittest.main()
