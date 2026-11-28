import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class HogwartsReferenceTests(unittest.TestCase):
    def test_four_houses_and_house_ghosts_are_consistent(self):
        data=json.loads((ROOT/"database/hogwarts_reference.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["houses"]),4)
        ghost_ids={x["ghost_id"] for x in data["ghosts"]}
        for house in data["houses"]:
            self.assertIn(house["ghost_id"],ghost_ids)
    def test_quidditch_team_and_scoring_are_structured(self):
        data=json.loads((ROOT/"database/hogwarts_reference.json").read_text(encoding="utf-8"))
        q=data["quidditch"]
        self.assertEqual(q["team_size"],7)
        self.assertEqual(sum(q["positions"].values()),7)
        self.assertEqual(next(x["score"] for x in q["equipment"] if x["name"]=="金探子"),150)
    def test_school_calendar_keeps_unknown_dates_null(self):
        data=json.loads((ROOT/"database/hogwarts_reference.json").read_text(encoding="utf-8"))
        self.assertEqual(data["school_year"][0]["date"],"09-01")
        self.assertTrue(all(x["date"] is None for x in data["school_year"][1:]))

if __name__=="__main__": unittest.main()
