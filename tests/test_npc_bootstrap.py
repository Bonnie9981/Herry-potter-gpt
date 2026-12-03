import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"

def read(name):
    return json.loads((DB / name).read_text(encoding="utf-8"))

from scripts.state_integrity import validate_npc_record

class NPCBootstrapTests(unittest.TestCase):
    def test_bootstrap_covers_roster_without_claiming_live_states(self):
        roster = read("rosters/1991-1992.json")
        data = read("npc_state_bootstrap_1991-1992.json")
        expected = {p["npc_id"] for group in ("staff", "students") for p in roster[group]}
        actual = {p["npc_id"] for p in data["records"]}
        self.assertEqual(actual, expected)
        self.assertEqual(data["counts"]["total"], len(expected))
        self.assertEqual(data["counts"]["live_states"], 0)
        self.assertEqual(data["status"], "reference_seed_not_live_simulation")
        self.assertIsNone(data["scenario_start"]["world_datetime"])

    def test_no_fabricated_location_activity_or_private_state(self):
        data = read("npc_state_bootstrap_1991-1992.json")
        for npc in data["records"]:
            self.assertEqual(npc["lifecycle_status"], "reference_seed_not_live")
            self.assertEqual(npc["current_state"]["status"], "not_spawned")
            self.assertIsNone(npc["current_state"]["location_id"])
            self.assertIsNone(npc["current_state"]["activity"])
            self.assertEqual(npc["schedule"], [])
            self.assertEqual(npc["inner_state"]["long_term_goals"], [])
            self.assertEqual(npc["inner_state"]["short_term_goals"], [])
            self.assertEqual(npc["memory"], [])
            self.assertEqual(npc["relationships"], [])

    def test_seeded_knowledge_is_self_only_and_provenanced(self):
        data = read("npc_state_bootstrap_1991-1992.json")
        registry = {x["source_id"] for x in read("source_registry.json")["records"]}
        for npc in data["records"]:
            for item in npc["knowledge"]["confirmed"]:
                self.assertEqual(item["disclosure_scope"], "self_only")
                self.assertEqual(item["acquisition_channel"], "self_awareness")
                self.assertIn(item["source_id"], registry)
                self.assertIsNone(item["acquired_at"])
                self.assertFalse(item["is_secret"])
            for group in ("beliefs", "witnessed_events", "heard_information", "secrets"):
                self.assertEqual(npc["knowledge"][group], [])

    def test_matrix_matches_bootstrap_and_grants_no_cross_npc_knowledge(self):
        states = read("npc_state_bootstrap_1991-1992.json")
        matrix = read("npc_knowledge_matrix_1991-1992.json")
        by_id = {x["npc_id"]: x for x in states["records"]}
        self.assertEqual(set(by_id), {x["npc_id"] for x in matrix["matrix"]})
        self.assertEqual(matrix["coverage"]["cross_npc_grants"], 0)
        self.assertEqual(matrix["coverage"]["plot_secret_grants"], 0)
        for row in matrix["matrix"]:
            expected = {x["knowledge_id"] for x in by_id[row["npc_id"]]["knowledge"]["confirmed"]}
            actual = {x["knowledge_id"] for x in row["seed_knowledge"]}
            self.assertEqual(actual, expected)
            self.assertIn("plot_secrets", row["blocked_by_default"])

    def test_each_seeded_record_passes_runtime_npc_integrity_contract(self):
        data = read("npc_state_bootstrap_1991-1992.json")
        for npc in data["records"]:
            self.assertEqual(validate_npc_record(npc), [], npc["npc_id"])

    def test_daily_routine_framework_never_invents_clock_times(self):
        data = read("npc_daily_routine_framework.json")
        self.assertEqual(data["status"], "coarse_routine_framework_not_personal_timetable")
        self.assertEqual({x["profile_id"] for x in data["profiles"]}, {"student_general", "staff_general"})
        for profile in data["profiles"]:
            self.assertGreaterEqual(len(profile["phases"]), 7 if profile["profile_id"] == "student_general" else 3)
            for phase in profile["phases"]:
                self.assertIsNone(phase["start"])
                self.assertIsNone(phase["end"])
                self.assertEqual(phase["certainty"], "general_framework") if phase["certainty"] not in {"school_rule_framework", "simulation_options_not_personal_facts", "unknown_until_sourced"} else None

if __name__ == "__main__":
    unittest.main()
