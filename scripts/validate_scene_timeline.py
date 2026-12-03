"""Validate the source-backed 1991-09-01 opening-scene timeline."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate(timeline: dict, roster: dict, locations: dict, registry: dict) -> list[str]:
    errors: list[str] = []
    try:
        date.fromisoformat(timeline.get("date", ""))
    except ValueError:
        errors.append("scene date must be a valid ISO date")
    if timeline.get("exact_clock_time") is not None:
        errors.append("exact_clock_time must remain null unless directly sourced")
    for flag in ("live_npc_states_created", "persistent_npc_positions_created", "persistent_knowledge_states_created"):
        if timeline.get(flag) is not False:
            errors.append(f"{flag} must remain false; timeline is not an active save")
    roster_ids = {
        row.get("npc_id")
        for section in ("staff", "students")
        for row in roster.get(section, [])
    }
    location_ids = {row.get("location_id") for row in locations.get("locations", [])}
    edge_index = {}
    for location in locations.get("locations", []):
        for edge in location.get("connections", []):
            edge_index[edge.get("edge_id")] = (location.get("location_id"), edge)
    source_types = {row.get("source_id"): row.get("source_type") for row in registry.get("records", [])}
    if not timeline.get("source_ids") or any(source_types.get(s) != "book_primary_source" for s in timeline.get("source_ids", [])):
        errors.append("scene timeline must cite registered primary book sources")
    events = timeline.get("events", [])
    sequences = [row.get("sequence") for row in events]
    if sequences != list(range(1, len(events) + 1)):
        errors.append("event sequence must be contiguous and ordered from 1")
    seen_event_ids = set()
    for index, event in enumerate(events):
        label = f"events[{index}]"
        event_id = event.get("event_id")
        if not event_id or event_id in seen_event_ids:
            errors.append(f"{label}: missing or duplicate event_id")
        seen_event_ids.add(event_id)
        if event.get("timestamp") is not None or event.get("duration_minutes") is not None:
            errors.append(f"{label}: exact timestamps and event durations must remain null")
        if not event.get("source_ids") or any(source_types.get(s) != "book_primary_source" for s in event.get("source_ids", [])):
            errors.append(f"{label}: event must cite registered primary book sources")
        path = event.get("location_sequence", [])
        if any(location_id not in location_ids for location_id in path):
            errors.append(f"{label}: unknown location in location_sequence")
        participants = event.get("participant_npc_ids", [])
        if any(npc_id not in roster_ids for npc_id in participants):
            errors.append(f"{label}: participant NPC is not in the year roster")
        groups = event.get("participant_groups", [])
        if any(not isinstance(group, str) or not group.strip() for group in groups):
            errors.append(f"{label}: participant_groups must contain non-empty identifiers")
        path_pairs = set(zip(path, path[1:]))
        for edge_id in event.get("movement_edge_ids", []):
            if edge_id not in edge_index:
                errors.append(f"{label}: unknown movement_edge_id {edge_id}")
                continue
            from_id, edge = edge_index[edge_id]
            if (from_id, edge.get("target_id")) not in path_pairs:
                errors.append(f"{label}: movement edge does not match consecutive scene locations")
            if timeline.get("date") not in edge.get("valid_dates", []):
                errors.append(f"{label}: movement edge is not valid on the scene date")
        for result in event.get("sorting_results", []):
            npc_id = result.get("npc_id")
            roster_row = next((row for section in ("staff", "students") for row in roster.get(section, []) if row.get("npc_id") == npc_id), None)
            if roster_row is None:
                errors.append(f"{label}: sorting result NPC is not in roster")
            elif roster_row.get("house") and roster_row.get("house") != result.get("house"):
                errors.append(f"{label}: sorting result conflicts with roster house")
        for knowledge in event.get("knowledge_events", []):
            kind = knowledge.get("type")
            if kind == "direct_observation":
                if knowledge.get("observer_npc_id") not in participants:
                    errors.append(f"{label}: direct observer must be present in the scene")
            elif kind == "direct_report":
                if knowledge.get("sender_npc_id") not in participants or knowledge.get("recipient_npc_id") not in participants:
                    errors.append(f"{label}: report sender and recipient must be present in the scene")
            else:
                errors.append(f"{label}: unsupported knowledge event type")
            if knowledge.get("source_event_id") != event_id or not knowledge.get("source_ids"):
                errors.append(f"{label}: knowledge event must link to its scene event and source")
        access = event.get("access_grant")
        if access:
            if access.get("granted_by_npc_id") not in participants:
                errors.append(f"{label}: access grantor must be present")
            if access.get("recipient_group") not in groups:
                errors.append(f"{label}: access grant recipient group must be present")
            if access.get("scope") != "this scene only; not a persistent password grant":
                errors.append(f"{label}: access grant must be scene-scoped, not persistent")
    return errors


def main() -> int:
    timeline = json.loads((ROOT / "database/scene_timeline_1991-09-01.json").read_text(encoding="utf-8"))
    roster = json.loads((ROOT / "database/rosters/1991-1992.json").read_text(encoding="utf-8"))
    locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
    errors = validate(timeline, roster, locations, registry)
    print(f"Validated {len(timeline.get('events', []))} scene events.")
    if errors:
        print(chr(10).join(errors))
        return 1
    print("Scene order, NPC roster membership, locations, route edges, knowledge scope and non-live-state gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
