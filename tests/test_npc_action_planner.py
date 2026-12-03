import unittest

from scripts.npc_action_planner import plan_npc_action


class NPCActionPlannerTests(unittest.TestCase):
    def setUp(self):
        self.npc = {
            "npc_id": "npc-1",
            "inner_profile": {"short_term_goals": ["finish assigned essay"], "long_term_goals": []},
            "current_state": {"location_id": "library"},
            "knowledge": {"confirmed": [], "beliefs": [], "witnessed_events": [], "heard_information": [], "secrets": []},
        }
        self.schedule = {
            "status": "scheduled", "schedule_id": "sched-1",
            "start": "09:00", "end": "10:00", "location_id": "library",
        }
        self.action = {
            "action_id": "act-1", "action_type": "study",
            "goal": "finish assigned essay", "duration_minutes": 20,
            "schedule_id": "sched-1", "location_id": "library",
            "preconditions": [{"condition": "essay materials available", "status": "satisfied", "evidence_id": "EV-1"}],
            "required_knowledge": [], "priority": 1, "source_status": "simulation_rule",
        }

    def test_plans_action_grounded_in_goal_and_schedule(self):
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [self.action])
        self.assertEqual(result["status"], "planned")
        self.assertEqual(result["selected_action"]["action_id"], "act-1")
        self.assertEqual(result["execution"], "not_executed")

    def test_unknown_or_conflicted_schedule_blocks_all_actions(self):
        for status in ("unknown", "conflict"):
            result = plan_npc_action(self.npc, "1991-09-02T09:20:00", {"status": status}, [self.action])
            self.assertEqual(result["status"], "blocked")
            self.assertIsNone(result["selected_action"])

    def test_schedule_must_cover_current_time(self):
        result = plan_npc_action(self.npc, "1991-09-02T10:00:00", self.schedule, [self.action])
        self.assertEqual(result["status"], "blocked")

    def test_candidate_must_match_schedule_id(self):
        action = dict(self.action, schedule_id="other")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "schedule_binding_mismatch")

    def test_untrusted_action_source_is_rejected(self):
        action = dict(self.action, source_status="unverified")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "action_source_status_not_trusted")

    def test_verified_action_requires_source_ids(self):
        action = dict(self.action, source_status="verified")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "verified_action_missing_source_ids")

    def test_satisfied_precondition_requires_evidence_reference(self):
        action = dict(self.action, preconditions=[{"condition": "permission", "status": "satisfied"}])
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "precondition_missing_evidence_reference")

    def test_candidate_cannot_invent_goal(self):
        action = dict(self.action, goal="secretly become headmaster")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "goal_not_recorded_for_npc")

    def test_unknown_precondition_blocks_action(self):
        action = dict(self.action, preconditions=[{"condition": "permission", "status": "unknown"}])
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "precondition_not_explicitly_satisfied")

    def test_missing_location_confirmation_blocks_action(self):
        self.npc["current_state"]["location_id"] = None
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [self.action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "npc_current_location_not_confirmed_at_schedule_location")

    def test_conflicting_location_blocks_action(self):
        action = dict(self.action, location_id="classroom")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "action_location_conflicts_with_schedule")

    def test_missing_required_knowledge_blocks_action(self):
        action = dict(self.action, required_knowledge=["knows the password"])
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [action])
        self.assertEqual(result["blocked_candidates"][0]["reason"], "required_knowledge_unavailable")

    def test_highest_priority_action_selected(self):
        other = dict(self.action, action_id="act-2", priority=2)
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [self.action, other])
        self.assertEqual(result["selected_action"]["action_id"], "act-2")

    def test_equal_priority_actions_conflict(self):
        other = dict(self.action, action_id="act-2")
        result = plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [self.action, other])
        self.assertEqual(result["status"], "conflict")

    def test_planner_does_not_mutate_npc_or_actions(self):
        import copy
        npc_before, action_before = copy.deepcopy(self.npc), copy.deepcopy(self.action)
        plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, [self.action])
        self.assertEqual(self.npc, npc_before)
        self.assertEqual(self.action, action_before)

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            plan_npc_action(self.npc, "bad-time", self.schedule, [self.action])
        with self.assertRaises(TypeError):
            plan_npc_action(self.npc, "1991-09-02T09:20:00", self.schedule, None)


if __name__ == "__main__":
    unittest.main()
