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
        self.assertEqual(len(self.audit["records"]), 9)

    def test_locator_discovery_never_claims_primary_text_verification_or_route(self):
        row = self.audit["records"][0]
        row["primary_text_checked"] = True
        row["route_authorized"] = True
        errors = validate({"records": [row] + self.audit["records"][1:]}, self.evidence, self.registry)
        self.assertTrue(any("independently checked" in error for error in errors))
        self.assertTrue(any("cannot authorize a route" in error for error in errors))

    def test_later_year_evidence_is_not_silently_time_shifted(self):
        row = next(item for item in self.audit["records"] if item["claim_id"] == "LOC-EV-008")
        self.assertEqual(row["target_year_applicability"], "not_applicable_to_1991_1992_without_first_year_evidence")
        self.assertFalse(row["route_authorized"])

    def test_slytherin_connection_stays_without_primary_locator(self):
        row = next(item for item in self.audit["records"] if item["claim_id"] == "LOC-EV-005")
        self.assertEqual(row["locator_status"], "no_primary_locator_found")
        self.assertEqual(row["chapter_locators"], [])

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
