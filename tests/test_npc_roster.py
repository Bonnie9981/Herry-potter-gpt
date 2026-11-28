import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class RosterTests(unittest.TestCase):
    def test_1991_roster_is_year_scoped_and_not_active_state(self):
        roster=json.loads((ROOT/"database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        self.assertEqual(roster["setting_period"],"1991-1992")
        self.assertEqual(roster["status"],"reference_roster_not_active_save_state")
        self.assertTrue(all(not p["active_state_created"] for p in roster["staff"]+roster["students"]))
    def test_uncertain_identity_remains_unverified(self):
        roster=json.loads((ROOT/"database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        person=next(p for p in roster["students"] if p["npc_id"]=="patil_name_unresolved")
        self.assertEqual(person["source_status"],"unverified")
        self.assertIsNone(person["house"])
    def test_roster_sources_resolve(self):
        registry=json.loads((ROOT/"database/source_registry.json").read_text(encoding="utf-8"))
        ids={x["source_id"] for x in registry["records"]}
        roster=json.loads((ROOT/"database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        for person in roster["staff"]+roster["students"]:
            self.assertTrue(set(person["source_ids"]) <= ids)

if __name__=="__main__": unittest.main()
