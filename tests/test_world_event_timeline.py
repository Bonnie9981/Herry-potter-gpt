import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"

def load(name):
    return json.loads((DB / name).read_text(encoding="utf-8"))

class WorldEventTimelineTests(unittest.TestCase):
    def test_event_ids_and_order_are_unique(self):
        data = load("world_event_timeline_1991-1992.json")
        ids = [e["event_id"] for e in data["events"]]
        orders = [e["order"] for e in data["events"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(orders), len(set(orders)))
        self.assertEqual(orders, sorted(orders))

    def test_sources_participants_and_locations_resolve(self):
        data = load("world_event_timeline_1991-1992.json")
        source_ids = {r["source_id"] for r in load("source_registry.json")["records"]}
        locations = {x["location_id"] for x in load("locations.json")["locations"]}
        roster = load("rosters/1991-1992.json")
        people = {p["npc_id"] for p in roster["staff"] + roster["students"]}
        for event in data["events"]:
            self.assertTrue(set(event["source_ids"]).issubset(source_ids), event["event_id"])
            self.assertTrue(set(event["location_ids"]).issubset(locations), event["event_id"])
            self.assertTrue(set(event["participants"]).issubset(people), event["event_id"])

    def test_unknown_dates_are_not_fabricated(self):
        data = load("world_event_timeline_1991-1992.json")
        for event in data["events"]:
            if event["date_precision"] in {"relative_order", "month_or_season", "unknown"}:
                self.assertIsNone(event["date"], event["event_id"])
            if event["date_precision"] in {"exact_date", "holiday_date"}:
                self.assertRegex(event["date"], r"^199[12]-\d{2}-\d{2}$")

    def test_timeline_does_not_auto_grant_npc_knowledge(self):
        data = load("world_event_timeline_1991-1992.json")
        for event in data["events"]:
            self.assertIn("host_notes", event)
            self.assertNotIn("known_by", event)
            self.assertNotIn("all_npcs_know", event)

if __name__ == "__main__":
    unittest.main()
