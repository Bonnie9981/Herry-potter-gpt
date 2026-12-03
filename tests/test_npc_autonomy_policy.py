import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_npc_autonomy_policy import validate_policy


class NPCAutonomyPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = json.loads((ROOT / "database/npc_autonomy_policy.json").read_text(encoding="utf-8"))

    def test_policy_passes_all_bounded_autonomy_gates(self):
        self.assertEqual(validate_policy(self.policy), [])

    def test_inference_cannot_create_persistent_secrets_or_knowledge(self):
        altered = json.loads(json.dumps(self.policy))
        altered["provenance_policy"]["inference"]["may_transfer_knowledge"] = True
        self.assertTrue(any("may_transfer_knowledge" in error for error in validate_policy(altered)))

    def test_unknown_locations_and_schedules_fail_closed(self):
        altered = json.loads(json.dumps(self.policy))
        altered["unknown_state_policy"]["location"]["policy"] = "guess_from_routine"
        altered["unknown_state_policy"]["schedule"]["policy"] = "assume_standard_timetable"
        errors = validate_policy(altered)
        self.assertTrue(any("location must remain unknown" in error for error in errors))
        self.assertTrue(any("schedule must remain unknown" in error for error in errors))

    def test_simulation_rules_require_explicit_activation(self):
        altered = json.loads(json.dumps(self.policy))
        altered["provenance_policy"]["simulation_rule"]["requires_sim_activation"] = False
        self.assertTrue(any("explicit SIM activation" in error for error in validate_policy(altered)))

    def test_policy_does_not_claim_to_initialize_a_sim(self):
        altered = json.loads(json.dumps(self.policy))
        altered["status"] = "active"
        self.assertTrue(any("must not claim to initialize active SIM state" in error for error in validate_policy(altered)))


if __name__ == "__main__":
    unittest.main()
