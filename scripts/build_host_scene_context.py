#!/usr/bin/env python3
"""Compile source-backed, ephemeral host packets for the 1991-09-01 opening scene.

This is a scene-context compiler, not a persistent world simulator. It deliberately
keeps unknown times, NPC schedules, private goals, and off-screen positions unknown.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from .scene_knowledge_bridge import build_scene_knowledge_snapshot
except ImportError:  # direct execution: python scripts/build_host_scene_context.py
    from scene_knowledge_bridge import build_scene_knowledge_snapshot


def build_host_scene_context(
    timeline: dict[str, Any],
    profiles_data: dict[str, Any],
    known_location_ids: set[str] | None = None,
    through_sequence: int | None = None,
) -> dict[str, Any]:
    """Build an event-by-event host packet without creating persistent NPC state."""
    if timeline.get("live_npc_states_created") is not False:
        raise ValueError("opening scene must not claim to create live NPC states")
    if timeline.get("persistent_npc_positions_created") is not False:
        raise ValueError("opening scene must not claim persistent NPC positions")
    if timeline.get("persistent_knowledge_states_created") is not False:
        raise ValueError("opening scene must not claim persistent knowledge states")

    profiles = profiles_data.get("profiles")
    if not isinstance(profiles, list):
        raise ValueError("NPC profiles must be a list")
    profile_by_id = {
        profile.get("npc_id"): profile
        for profile in profiles
        if isinstance(profile, dict) and isinstance(profile.get("npc_id"), str)
    }
    if len(profile_by_id) != len(profiles):
        raise ValueError("NPC profile IDs must be present and unique")

    all_events = timeline.get("events")
    if not isinstance(all_events, list) or not all_events:
        raise ValueError("scene timeline must contain events")
    sequences = [event.get("sequence") for event in all_events]
    if any(type(value) is not int for value in sequences):
        raise ValueError("every scene event requires an integer sequence")
    if sequences != sorted(sequences) or len(set(sequences)) != len(sequences):
        raise ValueError("scene event sequences must be strictly increasing")

    selected_events = [
        event for event in all_events
        if through_sequence is None or event["sequence"] <= through_sequence
    ]
    if not selected_events:
        raise ValueError("no scene events selected")
    if through_sequence is not None and through_sequence < 1:
        raise ValueError("through_sequence must be a positive integer")

    event_packets: list[dict[str, Any]] = []
    for index, event in enumerate(selected_events):
        event_id = event.get("event_id")
        event_sources = event.get("source_ids")
        locations = event.get("location_sequence")
        participants = event.get("participant_npc_ids", [])
        if not isinstance(event_id, str) or not event_id:
            raise ValueError("scene event is missing event_id")
        if not isinstance(event_sources, list) or not event_sources:
            raise ValueError(f"{event_id}: source_ids are required")
        if not isinstance(locations, list) or not locations:
            raise ValueError(f"{event_id}: location_sequence is required")
        if any(not isinstance(location_id, str) or not location_id for location_id in locations):
            raise ValueError(f"{event_id}: location_sequence contains an invalid ID")
        if known_location_ids is not None:
            missing_locations = [location_id for location_id in locations if location_id not in known_location_ids]
            if missing_locations:
                raise ValueError(f"{event_id}: unknown location IDs: {missing_locations}")
        if not isinstance(participants, list) or len(participants) != len(set(participants)):
            raise ValueError(f"{event_id}: participant_npc_ids must be a unique list")

        actor_states = []
        for npc_id in participants:
            profile = profile_by_id.get(npc_id)
            if profile is None:
                raise ValueError(f"{event_id}: NPC {npc_id!r} has no reference profile")
            identity = profile.get("identity", {})
            actor_states.append({
                "npc_id": npc_id,
                "name": profile.get("name"),
                "category": profile.get("category"),
                "identity": identity,
                "public_facts": profile.get("public_facts", []),
                "source_ids": profile.get("source_ids", []),
                "source_status": profile.get("source_status", "unverified"),
                "scene_presence": "named_in_source_scene",
                "scene_location_id_at_event_end": locations[-1],
                "scene_location_scope_event_id": event_id,
                "scene_activity": event.get("event_type"),
                "personal_schedule": None,
                "private_goals": None,
                "private_secrets": None,
                "persistent_state_created": False,
            })

        # Knowledge is compiled only through the current event. Later scene
        # information is therefore unavailable to earlier event packets.
        knowledge_timeline = {
            "scene_id": timeline.get("scene_id"),
            "events": selected_events[: index + 1],
        }
        knowledge_snapshot = build_scene_knowledge_snapshot(knowledge_timeline)

        event_packets.append({
            "event_id": event_id,
            "sequence": event["sequence"],
            "event_type": event.get("event_type"),
            "source_ids": event_sources,
            "location_sequence": locations,
            "scene_location_id_at_event_end": locations[-1],
            "movement_edge_ids": event.get("movement_edge_ids", []),
            "participant_npc_ids": participants,
            "participant_groups": event.get("participant_groups", []),
            "participant_group_completeness": "incomplete_or_not_individually_enumerated",
            "scene_actor_states": actor_states,
            "scene_entities": event.get("scene_entities", []),
            "sorting_results": event.get("sorting_results", []),
            "access_grant": event.get("access_grant"),
            "timestamp": event.get("timestamp"),
            "duration_minutes": event.get("duration_minutes"),
            "knowledge_snapshot": knowledge_snapshot,
        })

    return {
        "status": "host_scene_context_ready",
        "scene_id": timeline.get("scene_id"),
        "title": timeline.get("title"),
        "date": timeline.get("date"),
        "time_of_day": timeline.get("time_of_day"),
        "exact_clock_time": timeline.get("exact_clock_time"),
        "source_ids": timeline.get("source_ids", []),
        "source_locator": timeline.get("source_locator"),
        "verification_status": timeline.get("verification_status"),
        "scope": "ephemeral source-backed scene packets; not a persistent simulation save",
        "events_included": len(event_packets),
        "event_packets": event_packets,
        "host_guardrails": [
            "Only named NPCs receive scene-presence records; an omitted NPC is not thereby proven absent.",
            "Scene-end location is scoped to that event and is not a persistent current position.",
            "Unknown clock times, event durations, personal schedules, private goals, and private secrets remain null or unknown.",
            "Incomplete participant groups are not expanded into invented named NPCs.",
            "Knowledge is cumulative only through the current event and follows explicit observation/report rules.",
            "Canon baseline outcomes are references; player intervention may branch the simulation.",
            "This packet supports the 1991-09-01 opening scene only, not unrestricted year-round navigation or autonomous off-screen life.",
        ],
        "persistent_npc_states_created": False,
        "persistent_world_state_created": False,
        "player_save_created": False,
    }


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--through-sequence",
        type=int,
        default=None,
        help="include scene events only through this sequence number",
    )
    args = parser.parse_args()

    timeline = _load_json(root / "database" / "scene_timeline_1991-09-01.json")
    profiles = _load_json(root / "database" / "npc_reference_profiles.json")
    locations = _load_json(root / "database" / "locations.json")
    location_ids = {
        item["location_id"]
        for item in locations.get("locations", [])
        if isinstance(item, dict) and isinstance(item.get("location_id"), str)
    }
    packet = build_host_scene_context(
        timeline,
        profiles,
        known_location_ids=location_ids,
        through_sequence=args.through_sequence,
    )
    print(json.dumps(packet, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
