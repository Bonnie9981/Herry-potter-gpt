import copy
import unittest
import json
from pathlib import Path
from scripts.migrate_save import migrate_v1_to_v2

class SaveMigrationTests(unittest.TestCase):
    def setUp(self):
        self.legacy={
          "save_id":"main","save_version":"1.0.0","status":"not_started",
          "player":{"name":"Test","pronouns":"they/them","house":"Ravenclaw",
                    "year":"1","attributes":{"mystery_stat":73},
                    "condition":"healthy","custom_extension":{"x":1}},
          "world_clock":{"date":"1991-09-01","time":"08:00","weekday":"Sunday","term":"Autumn","custom_clock_note":"preserve-me"},
          "inventory":[{"item_id":"wand","quantity":1}],
          "class_progress":[],"relationships":[],"quest_flags":{"intro":True},
          "event_log":[{"event_id":"e1"}],"pending_changes":[],"continuity_notes":[],
          "custom_top_level":{"keep":True}
        }
    def test_migration_is_explicit_and_preserves_unknown_data(self):
        original=copy.deepcopy(self.legacy)
        result=migrate_v1_to_v2(self.legacy,"SIM-007")
        self.assertEqual(self.legacy,original)
        self.assertEqual(result["save_version"],"2.0.0")
        self.assertEqual(result["save_id"],"SIM-007")
        self.assertEqual(result["player"]["gender_or_pronouns"],"they/them")
        self.assertEqual(result["inventory"],self.legacy["inventory"])
        self.assertEqual(result["event_log"],self.legacy["event_log"])
        self.assertEqual(result["legacy_fields"]["world_clock"]["custom_clock_note"],"preserve-me")
        self.assertEqual(result["legacy_fields"]["player_attributes"],{"mystery_stat":73})
        self.assertEqual(result["legacy_fields"]["player"]["custom_extension"],{"x":1})
        self.assertEqual(result["legacy_fields"]["top_level"]["custom_top_level"],{"keep":True})
    def test_repository_legacy_fixture_migrates_without_touching_source(self):
        source_path=Path(__file__).resolve().parents[1]/"saves"/"current-game.json"
        source=json.loads(source_path.read_text(encoding="utf-8"))
        before=source_path.read_text(encoding="utf-8")
        result=migrate_v1_to_v2(source,"SIM-002")
        self.assertEqual(result["migration"]["source_save_id"],"main")
        self.assertEqual(result["save_id"],"SIM-002")
        self.assertEqual(source_path.read_text(encoding="utf-8"),before)
        self.assertEqual(result["save_version"],"2.0.0")
    def test_rejects_unsupported_version(self):
        bad=copy.deepcopy(self.legacy); bad["save_version"]="0.9"
        with self.assertRaises(ValueError): migrate_v1_to_v2(bad,"SIM-007")
    def test_requires_valid_simulation_id(self):
        with self.assertRaises(ValueError): migrate_v1_to_v2(self.legacy,"main")
    def test_unknown_fields_do_not_become_guessed_stats(self):
        result=migrate_v1_to_v2(self.legacy,"SIM-008")
        self.assertEqual(result["player"]["basic_abilities"],{})
        self.assertIn("mystery_stat",result["legacy_fields"]["player_attributes"])

if __name__=="__main__": unittest.main()
