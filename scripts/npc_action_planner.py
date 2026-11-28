"""Conservative NPC action selector; it never invents goals or executes actions."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from scripts.npc_knowledge import knowledge_access

TRUSTED_ACTION_STATUSES = {"verified", "canon_confirmed", "simulation_rule", "player_custom"}


def _explicit_goals(npc: dict) -> set[str]:
    profile = npc.get("inner_profile") or {}
    goals = set()
    for key in ("short_term_goals", "long_term_goals"):
        values = profile.get(key, [])
        if isinstance(values, list):
            goals.update(value for value in values if isinstance(value, str) and value.strip())
    return goals


def _validate_candidate(candidate: dict) -> str | None:
    if not isinstance(candidate, dict):
        return "candidate_not_object"
    if not candidate.get("action_id"):
        return "missing_action_id"
    if not candidate.get("goal"):
        return "missing_explicit_goal"
    duration = candidate.get("duration_minutes")
    if type(duration) is not int or duration <= 0:
        return "duration_must_be_positive_integer"
    if not candidate.get("schedule_id"):
        return "missing_schedule_binding"
    if candidate.get("source_status") not in TRUSTED_ACTION_STATUSES:
        return "action_source_status_not_trusted"
    if candidate.get("source_status") in {"verified", "canon_confirmed"} and not candidate.get("source_ids"):
        return "verified_action_missing_source_ids"
    if not isinstance(candidate.get("preconditions"), list):
        return "preconditions_must_be_list"
    for condition in candidate["preconditions"]:
        if not isinstance(condition, dict) or not condition.get("condition"):
            return "malformed_precondition"
        if condition.get("status") != "satisfied":
            return "precondition_not_explicitly_satisfied"
        if not any(condition.get(key) for key in ("evidence_id", "source_id", "source_event_id")):
            return "precondition_missing_evidence_reference"
    required_knowledge = candidate.get("required_knowledge", [])
    if not isinstance(required_knowledge, list) or any(not isinstance(item, str) or not item.strip() for item in required_knowledge):
        return "required_knowledge_must_be_list_of_claims"
    return None


def plan_npc_action(
    npc: dict,
    world_datetime: str,
    schedule_result: dict,
    candidate_actions: list[dict],
) -> dict:
    """Select one explicitly queued action that is grounded in goal + schedule.

    The function is read-only. It will not choose an action when schedule is
    unknown/conflicted, the goal is not recorded, prerequisites are unknown,
    required knowledge is unavailable, or the NPC's current location is not
    consistent with the scheduled location.
    """
    try:
        now = datetime.fromisoformat(world_datetime)
    except (TypeError, ValueError):
        raise ValueError("world_datetime must be ISO-8601")
    if not isinstance(schedule_result, dict):
        raise TypeError("schedule_result must be an object")
    if not isinstance(candidate_actions, list):
        raise TypeError("candidate_actions must be a list")

    npc_id = npc.get("npc_id", "<unknown>")
    blocked = []
    if schedule_result.get("status") != "scheduled":
        return {
            "npc_id": npc_id,
            "status": "blocked",
            "reason": "schedule is not resolved as scheduled; unknown is not free time",
            "selected_action": None,
            "blocked_candidates": [
                {"action_id": item.get("action_id") if isinstance(item, dict) else None,
                 "reason": "schedule_not_resolved"}
                for item in candidate_actions
            ],
        }

    try:
        start = datetime.strptime(schedule_result["start"], "%H:%M").time()
        end = datetime.strptime(schedule_result["end"], "%H:%M").time()
    except (KeyError, TypeError, ValueError):
        raise ValueError("scheduled result requires valid start and end HH:MM")
    if not (start <= now.time() < end):
        return {
            "npc_id": npc_id, "status": "blocked",
            "reason": "world time is outside the resolved schedule interval",
            "selected_action": None, "blocked_candidates": [],
        }

    schedule_id = schedule_result.get("schedule_id")
    scheduled_location = schedule_result.get("location_id")
    current_location = (npc.get("current_state") or {}).get("location_id")
    goals = _explicit_goals(npc)
    eligible = []

    for index, candidate in enumerate(candidate_actions):
        reason = _validate_candidate(candidate)
        if reason:
            blocked.append({"index": index, "action_id": candidate.get("action_id") if isinstance(candidate, dict) else None, "reason": reason})
            continue
        if candidate["schedule_id"] != schedule_id:
            blocked.append({"index": index, "action_id": candidate["action_id"], "reason": "schedule_binding_mismatch"})
            continue
        if candidate["goal"] not in goals:
            blocked.append({"index": index, "action_id": candidate["action_id"], "reason": "goal_not_recorded_for_npc"})
            continue
        required_location = candidate.get("location_id")
        if required_location is not None and required_location != scheduled_location:
            blocked.append({"index": index, "action_id": candidate["action_id"], "reason": "action_location_conflicts_with_schedule"})
            continue
        if scheduled_location is not None and current_location != scheduled_location:
            blocked.append({"index": index, "action_id": candidate["action_id"], "reason": "npc_current_location_not_confirmed_at_schedule_location"})
            continue
        missing_claims = [
            claim for claim in candidate.get("required_knowledge", [])
            if not knowledge_access(npc, claim).get("can_reference")
        ]
        if missing_claims:
            blocked.append({"index": index, "action_id": candidate["action_id"], "reason": "required_knowledge_unavailable", "claims": missing_claims})
            continue
        eligible.append(candidate)

    if not eligible:
        return {"npc_id": npc_id, "status": "no_eligible_action", "selected_action": None, "blocked_candidates": blocked}

    def priority(action: dict) -> float:
        value = action.get("priority", 0)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return 0
        return value

    highest = max(priority(action) for action in eligible)
    top = [action for action in eligible if priority(action) == highest]
    if len(top) != 1:
        return {
            "npc_id": npc_id, "status": "conflict",
            "reason": "multiple eligible actions share the highest priority",
            "candidates": [action["action_id"] for action in top],
            "selected_action": None, "blocked_candidates": blocked,
        }

    selected = top[0]
    return {
        "npc_id": npc_id,
        "status": "planned",
        "selected_action": {
            "action_id": selected["action_id"],
            "action_type": selected.get("action_type"),
            "goal": selected["goal"],
            "duration_minutes": selected["duration_minutes"],
            "schedule_id": selected["schedule_id"],
            "location_id": selected.get("location_id", scheduled_location),
            "preconditions": selected["preconditions"],
            "required_knowledge": selected.get("required_knowledge", []),
            "source_status": selected.get("source_status", "unverified"),
        },
        "blocked_candidates": blocked,
        "execution": "not_executed",
    }
