import json
import unittest
from pathlib import Path

from scripts.validate_location_primary_locator_audit import validate

ROOT = Path(__file__).resolve().parents[1]


class LocationPrimaryLocatorAuditTests(unittest.TestCase):
    def setUp(self):
        self.audit = json.loads((ROOT / "database/location_primary_locator_audit.json").read_text(encoding="utf-8"))
        self.evidence = json.loads((ROOT / "database/location_evidence_records.json").read_text(encoding="utf-8"))
        self.registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))

    def test_all_nine_evidence_claims_have_one_audit_row(self):
        self.assertEqual(validate(self.audit, self.evidence, self.registry), [])
        self.assertEqual(len(self.audit["records"]), 10)

    def test_locator_discovery_never_claims_primary_text_verification_or_route(self):
        row = self.audit["records"][0]
        row["primary_text_checked"] = False
        row["route_authorized"] = True
        errors = validate({"records": [row] + self.audit["records"][1:]}, self.evidence, self.registry)
        self.assertTrue(any("must match actual primary text inspection" in error for error in errors))
        self.assertTrue(any("cannot authorize a route" in error for error in errors))

    def test_later_year_evidence_is_not_silently_time_shifted(self):
        row = next(item for item in self.audit["records"] if item["claim_id"] == "LOC-EV-008")
        self.assertEqual(row["target_year_applicability"], "not_applicable_to_1991_1992_without_first_year_evidence")
        self.assertFalse(row["route_authorized"])
        self.assertTrue(row["primary_text_checked"])
        self.assertIn("does not explicitly state", row["primary_text_inspections"][0]["limitations"])

    def test_slytherin_common_room_has_second_year_primary_locator_only(self):
        row = next(item for item in self.audit["records"] if item["claim_id"] == "LOC-EV-005")
        self.assertEqual(row["locator_status"], "primary_text_inspected")
        self.assertEqual(row["chapter_locators"][0]["chapter"], 12)
        self.assertEqual(row["target_year_applicability"], "later_year_only_1992_1993")
        self.assertFalse(row["route_authorized"])

    def test_ps7_boat_arrival_is_directly_inspected(self):
        row = next(item for item in self.audit["records"] if item["claim_id"] == "LOC-EV-010")
        self.assertTrue(row["primary_text_checked"])
        self.assertEqual(row["chapter_locators"][0]["chapter"], 7)
        self.assertEqual(row["target_year_applicability"], "direct_1991_09_01_scene_only")

    def test_inspection_flag_requires_actual_inspection_record(self):
        row = self.audit["records"][0]
        row["primary_text_inspections"] = []
        self.assertTrue(any("must match actual primary text inspection" in error for error in validate(self.audit, self.evidence, self.registry)))

    def test_unknown_candidate_source_is_rejected(self):
        row = self.audit["records"][0]
        row["candidate_primary_sources"] = ["SRC-NOT-REGISTERED"]
        self.assertTrue(any("unresolved candidate source" in error for error in validate(self.audit, self.evidence, self.registry)))

    def test_secondary_sources_cannot_be_declared_primary(self):
        row = self.audit["records"][0]
        row["candidate_primary_sources"] = ["SRC-HPLEX-GREAT-HALL"]
        self.assertTrue(any("candidate sources must be book_primary_source or official_supplement" in error for error in validate(self.audit, self.evidence, self.registry)))


if __name__ == "__main__":
    unittest.main()
