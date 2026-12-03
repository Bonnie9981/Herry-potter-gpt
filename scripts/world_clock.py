"""Deterministic clock arithmetic for the chat-hosted simulation."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

def advance_clock(start_iso: str, duration_minutes: int, timezone_name: str | None = None) -> dict:
    if type(duration_minutes) is not int or duration_minutes < 0:
        raise ValueError("duration_minutes must be a non-negative integer")
    try:
        start=datetime.fromisoformat(start_iso)
    except ValueError as exc:
        raise ValueError("start_iso must be ISO-8601") from exc
    if timezone_name:
        try:
            zone=ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"unknown IANA timezone: {timezone_name}") from exc
        if start.tzinfo is None:
            start=start.replace(tzinfo=zone)
        else:
            start=start.astimezone(zone)
        end=(start.astimezone(timezone.utc)+timedelta(minutes=duration_minutes)).astimezone(zone)
    else:
        end=start+timedelta(minutes=duration_minutes)
    return {
        "started_at":start.isoformat(),
        "ended_at":end.isoformat(),
        "duration_minutes":duration_minutes,
        "timezone":timezone_name
    }

def build_action_record(*, action_id: str, actor_id: str, action_type: str,
                        start_iso: str, duration_minutes: int,
                        location_before: str | None, location_after: str | None,
                        outcome: str | None = None, event_id: str | None = None,
                        costs: list | None = None, preconditions: list | None = None,
                        cost_reason: str | None = None,
                        duration_source_status: str = "simulation_rule",
                        timezone_name: str | None = None) -> dict:
    clock=advance_clock(start_iso,duration_minutes,timezone_name)
    if outcome is not None and not event_id:
        raise ValueError("a resolved action requires event_id")
    return {
        "action_id":action_id,"actor_id":actor_id,"action_type":action_type,
        **clock,"location_before":location_before,"location_after":location_after,
        "costs":costs or [],"preconditions":preconditions or [],
        "outcome":outcome,"event_id":event_id,"cost_reason":cost_reason,
        "duration_source_status":duration_source_status
    }
