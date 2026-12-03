"""Evaluate only explicit, sourced NPC schedule entries; never invent free-time location."""
from __future__ import annotations

from datetime import datetime


TRUSTED_SCHEDULE_STATUSES = {"verified", "canon_confirmed", "simulation_rule", "player_custom"}
VALID_RECURRENCES = {"once", "daily", "weekly"}


def _exception_matches(entry: dict, date_text: str) -> bool:
    for exception in entry.get("exceptions", []):
        if isinstance(exception, str) and exception == date_text:
            return True
        if isinstance(exception, dict) and exception.get("date") == date_text:
            return True
    return False


def _entry_applies(entry: dict, now: datetime) -> bool:
    recurrence = entry.get("recurrence")
    if recurrence not in VALID_RECURRENCES:
        return False
    date_text = now.date().isoformat()
    if _exception_matches(entry, date_text):
        return False
    if recurrence == "once":
        return entry.get("date") == date_text
    if recurrence == "daily":
        return True
    return entry.get("day_pattern") == now.strftime("%A")


def evaluate_npc_schedule(npc: dict, world_datetime: str, active_rule_ids: set[str] | None = None) -> dict:
    """Return a sourced schedule result for an NPC at one world timestamp.

    Empty or unverified schedules return unknown, not 'free'. If equally
    prioritized entries overlap, the resolver reports a conflict rather than
    selecting an arbitrary activity.
    """
    try:
        now = datetime.fromisoformat(world_datetime)
    except (TypeError, ValueError):
        raise ValueError("world_datetime must be ISO-8601")

    npc_id = npc.get("npc_id", "<unknown>")
    active_rule_ids = active_rule_ids or set()
    applicable = []
    rejected = []
    for index, entry in enumerate(npc.get("schedule", [])):
        if not isinstance(entry, dict):
            rejected.append({"index": index, "reason": "schedule entry is not an object"})
            continue
        status = entry.get("source_status", "unverified")
        if status not in TRUSTED_SCHEDULE_STATUSES:
            rejected.append({"index": index, "reason": "schedule entry is not verified or explicitly configured"})
            continue
        if status in {"verified", "canon_confirmed"} and not entry.get("source_ids"):
            rejected.append({"index": index, "reason": "verified schedule entry has no source_ids"})
            continue
        if status == "simulation_rule":
            rule_id = entry.get("rule_id")
            if not isinstance(rule_id, str) or not rule_id:
                rejected.append({"index": index, "reason": "simulation_rule entry has no rule_id"})
                continue
            if rule_id not in active_rule_ids:
                rejected.append({"index": index, "reason": "simulation_rule is not activated in this SIM"})
                continue
        start, end = entry.get("start"), entry.get("end")
        if not isinstance(start, str) or not isinstance(end, str) or len(start) != 5 or len(end) != 5 or start >= end:
            rejected.append({"index": index, "reason": "invalid or unsupported start/end time"})
            continue
        if not _entry_applies(entry, now):
            continue
        current = now.strftime("%H:%M")
        if start <= current < end:
            applicable.append(entry)

    if not applicable:
        return {
            "npc_id": npc_id,
            "status": "unknown",
            "reason": "no applicable sourced schedule entry; absence of an entry does not prove free time",
            "location_id": None,
            "activity": None,
            "rejected_entries": rejected,
        }

    highest = max(int(entry.get("priority", 0)) for entry in applicable)
    top = [entry for entry in applicable if int(entry.get("priority", 0)) == highest]
    if len(top) > 1:
        return {
            "npc_id": npc_id,
            "status": "conflict",
            "reason": "multiple applicable entries share the highest priority",
            "candidates": [entry.get("schedule_id") for entry in top],
            "location_id": None,
            "activity": None,
            "rejected_entries": rejected,
        }

    selected = top[0]
    return {
        "npc_id": npc_id,
        "status": "scheduled",
        "schedule_id": selected.get("schedule_id"),
        "activity": selected.get("activity"),
        "location_id": selected.get("location_id"),
        "start": selected.get("start"),
        "end": selected.get("end"),
        "source_status": selected.get("source_status"),
        "source_ids": selected.get("source_ids", []),
        "rejected_entries": rejected,
    }
