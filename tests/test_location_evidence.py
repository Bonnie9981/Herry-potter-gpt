import json
import unittest
from pathlib import Path

from scripts.validate_location_evidence import validate


ROOT = Path(__file__).resolve().parents[1]


class LocationEvidenceValidationTests(unittest.TestCase):
    def setUp(self):
        self.evidence = json.loads((ROOT / "database/location_evidence_records.json").read_text(encoding="utf-8"))
        self.locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
        self.registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))

    def test_current_evidence_records_validate(self):
        self.assertEqual(validate(self.evidence, self.locations, self.registry), [])
        self.assertEqual(len(self.evidence["records"]), 10)

    def test_secondary_reconstruction_cannot_be_canon_or_route(self):
        record = next(x for x in self.evidence["records"] if x["claim_id"] == "LOC-EV-009")
        record["verification_status"] = "canon_confirmed"
        record["route_usable"] = True
        errors = validate({"records": [record]}, self.locations, self.registry)
        self.assertTrue(any("cannot independently establish canon" in x for x in errors))
        self.assertTrue(any("cannot directly authorize a canon route" in x for x in errors))

    def test_unknown_location_and_source_are_rejected(self):
        record = self.evidence["records"][0]
        record["entity_ids"] = ["not-a-location"]
        record["source_ids"] = ["not-a-source"]
        errors = validate({"records": [record]}, self.locations, self.registry)
        self.assertTrue(any("unresolved entity_ids" in x for x in errors))
        self.assertTrue(any("unresolved source_ids" in x for x in errors))

    def test_source_type_must_match_registry(self):
        record = next(x for x in self.evidence["records"] if x["claim_id"] == "LOC-EV-009")
        record["source_type"] = "book_primary_source"
        errors = validate({"records": [record]}, self.locations, self.registry)
        self.assertTrue(any("source_type does not match" in x for x in errors))

    def test_duplicate_claim_ids_are_rejected(self):
        record = self.evidence["records"][0]
        errors = validate({"records": [record, dict(record)]}, self.locations, self.registry)
        self.assertTrue(any("duplicate claim_id" in x for x in errors))

    def test_missing_time_scope_is_rejected(self):
        record = self.evidence["records"][0]
        record["time_scope"] = ""
        self.assertTrue(any("missing time_scope" in x for x in validate({"records": [record]}, self.locations, self.registry)))


if __name__ == "__main__":
    unittest.main()
