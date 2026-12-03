import copy
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.simulation_runtime import initialize_simulation, advance_simulation, write_new_save
from scripts.state_integrity import validate_npc_record, validate_event_log

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class SimulationRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.template = read("saves/SIM-TEMPLATE.json")
        self.bootstrap = read("database/npc_state_bootstrap_1991-1992.json")
        self.roster = read("database/rosters/1991-1992.json")
        self.locations = read("database/locations.json")
        self.location_ids = {x["location_id"] for x in self.locations["locations"]}

    def create_save(self):
        return initialize_simulation(
            self.template, self.bootstrap, self.roster,
            simulation_id="SIM-101",
            world_datetime="1991-09-01T20:00:00",
            player={"name": "Test Student", "location_id": "great_hall"},
            known_location_ids=self.location_ids,
        )

    def test_initialization_instantiates_roster_as_active_unknown_states(self):
        save = self.create_save()
        self.assertEqual(save["status"], "initialized")
        self.assertEqual(len(save["npc_states"]), 40)
        self.assertEqual(save["simulation_context"]["npc_population"]["initialized_records"], 40)
        self.assertEqual(save["simulation_context"]["npc_population"]["known_exact_locations"], 0)
        for npc in save["npc_states"]:
            self.assertTrue(npc["active_state_created"])
            self.assertEqual(npc["lifecycle_status"], "initialized_in_sim_unknown_state")
            self.assertEqual(npc["current_state"]["status"], "initialized_unknown")
            self.assertIsNone(npc["current_state"]["location_id"])
            self.assertIsNone(npc["current_state"]["activity"])
            self.assertEqual(npc["schedule"], [])
            self.assertEqual(npc["relationships"], [])
            self.assertEqual(npc["memory"], [])
            self.assertEqual(npc["inner_state"]["long_term_goals"], [])
            self.assertEqual(npc["inner_state"]["short_term_goals"], [])
            self.assertEqual(validate_npc_record(npc), [], npc["npc_id"])

    def test_initialization_preserves_self_knowledge_without_cross_grants(self):
        save = self.create_save()
        seed = {x["npc_id"]: x for x in self.bootstrap["records"]}
        for npc in save["npc_states"]:
            self.assertEqual(npc["knowledge"], seed[npc["npc_id"]]["knowledge"])
            for item in npc["knowledge"]["confirmed"]:
                self.assertEqual(item["disclosure_scope"], "self_only")
        self.assertEqual(save["event_log"][0]["in_world"], False)

    def test_initialization_does_not_mutate_templates_or_reference_seeds(self):
        template_before = copy.deepcopy(self.template)
        bootstrap_before = copy.deepcopy(self.bootstrap)
        self.create_save()
        self.assertEqual(self.template, template_before)
        self.assertEqual(self.bootstrap, bootstrap_before)

    def test_player_location_must_resolve_when_supplied(self):
        with self.assertRaisesRegex(ValueError, "known location index"):
            initialize_simulation(
                self.template, self.bootstrap, self.roster,
                simulation_id="SIM-102",
                world_datetime="1991-09-01T20:00:00",
                player={"name": "Test Student", "location_id": "made_up_room"},
                known_location_ids=self.location_ids,
            )

    def test_exact_clock_is_explicitly_player_custom_not_canon(self):
        save = self.create_save()
        self.assertEqual(save["simulation_context"]["clock"]["provenance"], "player_custom")
        self.assertFalse(save["simulation_context"]["clock"]["exact_time_is_canon"])

    def test_initialization_rejects_bad_ids_dates_and_player_names(self):
        with self.assertRaises(ValueError):
            initialize_simulation(self.template, self.bootstrap, self.roster, simulation_id="bad", world_datetime="1991-09-01T20:00:00", player={"name": "X"})
        with self.assertRaises(ValueError):
            initialize_simulation(self.template, self.bootstrap, self.roster, simulation_id="SIM-103", world_datetime="1993-01-01T20:00:00", player={"name": "X"})
        with self.assertRaises(ValueError):
            initialize_simulation(self.template, self.bootstrap, self.roster, simulation_id="SIM-104", world_datetime="1991-09-01T20:00:00+08:00", player={"name": "X"})
        with self.assertRaises(ValueError):
            initialize_simulation(self.template, self.bootstrap, self.roster, simulation_id="SIM-105", world_datetime="1991-09-01T20:00:00", player={"name": " "})

    def test_clock_advance_keeps_unknown_npc_states_unknown(self):
        save = self.create_save()
        result = advance_simulation(save, 30)
        self.assertEqual(result["world_datetime"], "1991-09-01T20:30:00")
        self.assertEqual(result["unknown_schedules"], 40)
        self.assertEqual(result["applied_scheduled_activities"], 0)
        for npc in save["npc_states"]:
            self.assertIsNone(npc["current_state"]["location_id"])
            self.assertIsNone(npc["current_state"]["activity"])
        self.assertEqual(len(validate_event_log(save["event_log"])), 0)

    def test_clock_advance_applies_player_custom_schedule_only_without_movement(self):
        save = self.create_save()
        npc = next(x for x in save["npc_states"] if x["npc_id"] == "harry_potter")
        npc["current_state"].update({"location_id": "great_hall", "status": "scene_observed"})
        npc["schedule"] = [{
            "schedule_id": "CUSTOM-HARRY-001",
            "date": "1991-09-01",
            "start": "20:15",
            "end": "20:45",
            "recurrence": "once",
            "activity": "player-configured supervised study",
            "location_id": "great_hall",
            "source_status": "player_custom",
            "source_ids": [],
            "priority": 10,
        }]
        result = advance_simulation(save, 20)
        self.assertEqual(result["applied_scheduled_activities"], 1)
        self.assertEqual(npc["current_state"]["activity"], "player-configured supervised study")
        self.assertEqual(npc["current_state"]["location_id"], "great_hall")
        self.assertEqual(npc["current_state"]["status"], "scheduled_activity_at_current_location")

    def test_simulation_rule_schedule_requires_activation_in_this_save(self):
        save = self.create_save()
        npc = next(x for x in save["npc_states"] if x["npc_id"] == "harry_potter")
        npc["current_state"].update({"location_id": "great_hall", "status": "scene_observed"})
        npc["schedule"] = [{
            "schedule_id": "RULE-HARRY-001",
            "rule_id": "RULE-TEST-LESSON",
            "date": "1991-09-01",
            "start": "20:15",
            "end": "20:45",
            "recurrence": "once",
            "activity": "configured lesson",
            "location_id": "great_hall",
            "source_status": "simulation_rule",
            "priority": 10,
        }]
        result = advance_simulation(save, 20)
        self.assertEqual(result["unknown_schedules"], 40)
        self.assertIsNone(npc["current_state"]["activity"])
        active_save = self.create_save()
        active_npc = next(x for x in active_save["npc_states"] if x["npc_id"] == "harry_potter")
        active_npc["current_state"].update({"location_id": "great_hall", "status": "scene_observed"})
        active_npc["schedule"] = copy.deepcopy(npc["schedule"])
        active_save["simulation_context"]["active_simulation_rules"] = ["RULE-TEST-LESSON"]
        result = advance_simulation(active_save, 20)
        self.assertEqual(active_npc["current_state"]["activity"], "configured lesson")
        self.assertEqual(result["applied_scheduled_activities"], 1)

    def test_clock_advance_never_teleports_for_schedule_location(self):
        save = self.create_save()
        npc = next(x for x in save["npc_states"] if x["npc_id"] == "harry_potter")
        npc["current_state"].update({"location_id": "great_hall", "status": "scene_observed"})
        npc["schedule"] = [{
            "schedule_id": "CUSTOM-HARRY-002",
            "date": "1991-09-01",
            "start": "20:15",
            "end": "20:45",
            "recurrence": "once",
            "activity": "player-configured library study",
            "location_id": "library",
            "source_status": "player_custom",
            "source_ids": [],
            "priority": 10,
        }]
        result = advance_simulation(save, 20)
        self.assertEqual(result["blocked_location_transitions"], 1)
        self.assertEqual(npc["current_state"]["location_id"], "great_hall")
        self.assertNotEqual(npc["current_state"]["activity"], "player-configured library study")

    def test_clock_cannot_cross_scenario_boundary(self):
        save = self.create_save()
        save["simulation_context"]["clock"]["world_datetime"] = "1992-08-31T23:50:00"
        with self.assertRaisesRegex(ValueError, "scenario boundary"):
            advance_simulation(save, 20)

    def test_save_writer_refuses_to_overwrite_existing_file(self):
        save = self.create_save()
        with TemporaryDirectory() as directory:
            destination = Path(directory) / "SIM-101.json"
            destination.write_text("keep-existing", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                write_new_save(save, destination)
            self.assertEqual(destination.read_text(encoding="utf-8"), "keep-existing")

    def test_round_trip_json_preserves_initialized_runtime(self):
        save = self.create_save()
        restored = json.loads(json.dumps(save, ensure_ascii=False))
        result = advance_simulation(restored, 15)
        self.assertEqual(result["world_datetime"], "1991-09-01T20:15:00")
        self.assertEqual(len(restored["npc_states"]), 40)
        self.assertEqual(restored["simulation_context"]["runtime_status"], "running")


if __name__ == "__main__":
    unittest.main()
