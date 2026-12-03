#!/usr/bin/env python3
"""Validate the bounded NPC autonomy policy used by the ChatGPT host."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "database" / "npc_autonomy_policy.json"


def validate_policy(policy: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_provenance = {"canon_confirmed", "inference", "simulation_rule", "player_directed"}
    if not required_provenance.issubset(set(policy.get("provenance_types", []))):
        errors.append("all four provenance types must be declared")

    required_fields = {"npc_id", "action_id", "intent", "provenance", "preconditions", "effects", "persistence_scope"}
    if not required_fields.issubset(set(policy.get("candidate_required_fields", []))):
        errors.append("candidate action schema is incomplete")

    provenance = policy.get("provenance_policy", {})
    inference = provenance.get("inference", {})
    if inference.get("default_persistence_scope") != "ephemeral":
        errors.append("inference actions must default to ephemeral scope")
    for flag in ("may_create_private_goal", "may_create_secret", "may_transfer_knowledge", "may_create_irreversible_event"):
        if inference.get(flag) is not False:
            errors.append(f"inference must not allow {flag}")

    simulation_rule = provenance.get("simulation_rule", {})
    if simulation_rule.get("requires_rule_id") is not True or simulation_rule.get("requires_sim_activation") is not True:
        errors.append("simulation rules require a rule_id and explicit SIM activation")

    unknowns = policy.get("unknown_state_policy", {})
    if unknowns.get("location", {}).get("policy") != "remain_unknown":
        errors.append("unknown NPC location must remain unknown")
    if unknowns.get("schedule", {}).get("policy") != "remain_unknown":
        errors.append("unknown NPC schedule must remain unknown")
    if unknowns.get("knowledge", {}).get("policy") != "no_transfer_without_explicit_observation_or_report":
        errors.append("knowledge transfer requires explicit observation or report")
    if unknowns.get("access", {}).get("policy") != "fail_closed":
        errors.append("unknown access must fail closed")

    branching = policy.get("player_branching", {})
    if branching.get("canon_timeline_is_baseline") is not True:
        errors.append("canon timeline must be identified as baseline")
    if branching.get("player_intervention_may_branch") is not True or branching.get("do_not_force_canon_outcome") is not True:
        errors.append("player intervention must be allowed to branch the timeline")

    if policy.get("status") != "host_policy_not_active_sim_state":
        errors.append("policy must not claim to initialize active SIM state")
    return errors


def main() -> int:
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    errors = validate_policy(policy)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: bounded NPC autonomy policy validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
