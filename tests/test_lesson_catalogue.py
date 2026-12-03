import json
import unittest
from pathlib import Path


class LessonCatalogueTests(unittest.TestCase):
    def test_subjects_have_valid_sources_teachers_and_year_gates(self):
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "database/source_registry.json").read_text(encoding="utf-8"))
        roster = json.loads((root / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
        catalogue = json.loads((root / "database/lesson_catalogue_1991-1992.json").read_text(encoding="utf-8"))
        source_ids = {x["source_id"] for x in registry["records"]}
        npc_ids = {x["npc_id"] for x in roster["staff"] + roster["students"]}
        subjects = catalogue["subjects"]
        self.assertEqual(len(subjects), 13)
        self.assertEqual(sum(x["first_year_required"] for x in subjects), 8)
        for subject in subjects:
            self.assertTrue(set(subject["source_ids"]).issubset(source_ids), subject["subject_id"])
            self.assertTrue(subject["weekly_slots"] is None)
            self.assertTrue(subject["lesson_order"] is None)
            self.assertFalse(subject["weekly_schedule_created"])
            if subject["teacher_id"] is not None:
                self.assertIn(subject["teacher_id"], npc_ids, subject["subject_id"])
            for evidence in subject.get("primary_text_lesson_evidence", []):
                self.assertIn(evidence["source_id"], source_ids)
                self.assertIn(evidence["teacher_id"], npc_ids)
                self.assertIsNone(evidence["exact_clock_time"])
        creatures = next(x for x in subjects if x["subject_id"] == "care_of_magical_creatures")
        self.assertIsNone(creatures["teacher_id"])
        self.assertFalse(creatures["first_year_required"])


    def test_teacher_pedagogy_notes_have_provenance(self):
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "database/source_registry.json").read_text(encoding="utf-8"))
        catalogue = json.loads((root / "database/lesson_catalogue_1991-1992.json").read_text(encoding="utf-8"))
        source_ids = {x["source_id"] for x in registry["records"]}
        for subject in catalogue["subjects"]:
            evidence = subject.get("teacher_pedagogy_evidence")
            if evidence:
                self.assertTrue(evidence["notes"])
                self.assertTrue(set(evidence["source_ids"]).issubset(source_ids))
                self.assertIn("scope_note", evidence)

    def test_world_and_curriculum_reference_lesson_catalogue(self):
        root = Path(__file__).resolve().parents[1]
        world = json.loads((root / "database/world.json").read_text(encoding="utf-8"))
        curriculum = json.loads((root / "database/curriculum/1991-1992.json").read_text(encoding="utf-8"))
        self.assertEqual(world["references"]["lesson_catalogue"], "lesson_catalogue_1991-1992.json")
        self.assertEqual(curriculum["lesson_catalogue_ref"], "../lesson_catalogue_1991-1992.json")


if __name__ == "__main__":
    unittest.main()
