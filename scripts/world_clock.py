"""Deterministic clock arithmetic for the chat-hosted simulation."""
from __future__ import annotations
from datetime import datetime, timedelta

def advance_clock(start_iso: str, duration_minutes: int) -> dict:
    if type(duration_minutes) is not int or duration_minutes < 0:
        raise ValueError("duration_minutes must be a non-negative integer")
    try:
        start=datetime.fromisoformat(start_iso)
    except ValueError as exc:
        raise ValueError("start_iso must be ISO-8601") from exc
    end=start+timedelta(minutes=duration_minutes)
    return {
        "started_at":start.isoformat(),
        "ended_at":end.isoformat(),
        "duration_minutes":duration_minutes
    }

def build_action_record(*, action_id: str, actor_id: str, action_type: str,
                        start_iso: str, duration_minutes: int,
                        location_before: str | None, location_after: str | None,
                        outcome: str | None = None, event_id: str | None = None,
                        costs: list | None = None, preconditions: list | None = None,
                        cost_reason: str | None = None,
                        duration_source_status: str = "simulation_rule") -> dict:
    clock=advance_clock(start_iso,duration_minutes)
    if outcome is not None and not event_id:
        raise ValueError("a resolved action requires event_id")
    return {
        "action_id":action_id,"actor_id":actor_id,"action_type":action_type,
        **clock,"location_before":location_before,"location_after":location_after,
        "costs":costs or [],"preconditions":preconditions or [],
        "outcome":outcome,"event_id":event_id,"cost_reason":cost_reason,
        "duration_source_status":duration_source_status
    }
