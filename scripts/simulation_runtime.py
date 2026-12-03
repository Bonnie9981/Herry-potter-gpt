"""Create and advance isolated SIM saves without inventing NPC state.

The initializer instantiates the reference roster as active simulation records,
but leaves unsupported location, schedule, goals, relationships and private
knowledge unknown. Clock values are explicitly player-custom inputs.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from .npc_scheduler import evaluate_npc_schedule
    from .world_clock import advance_clock
except ImportError:
    from npc_scheduler import evaluate_npc_schedule
    from world_clock import advance_clock


SIM_ID_RE = re.compile(r"^SIM-[0-9]{3,}$")
TERM_RANGE_START = "1991-09-01"
TERM_RANGE_END = "1992-08-31"


def _parse_datetime(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("world_datetime must be ISO-8601") from exc
    if parsed.tzinfo is not None:
        raise ValueError("world_datetime must be a local naive Hogwarts clock; do not mix real-world timezones")
    if not TERM_RANGE_START <= parsed.date().isoformat() <= TERM_RANGE_END:
        raise ValueError("world_datetime must fall within the 1991-1992 school-year scenario")
    return parsed


def _time_segment(hour: int) -> str:
    if 5 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 21:
        return "evening"
    return "night"


def initialize_simulation(
    template: dict[str, Any],
    bootstrap: dict[str, Any],
    roster: dict[str, Any],
    *,
    simulation_id: str,
    world_datetime: str,
    player: dict[str, Any],
    known_location_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Instantiate a new SIM with 40 bounded NPC records and an explicit clock."""
    if not isinstance(simulation_id, str) or not SIM_ID_RE.fullmatch(simulation_id):
        raise ValueError("simulation_id must look like SIM-001")
    now = _parse_datetime(world_datetime)
    if not isinstance(player, dict) or not isinstance(player.get("name"), str) or not player["name"].strip():
        raise ValueError("player.name must be a non-empty string")
    player_location = player.get("location_id")
    if player_location is not None and known_location_ids is not None and player_location not in known_location_ids:
        raise ValueError("player.location_id is not in the known location index")

    expected_ids = {
        entry["npc_id"]
        for group in ("staff", "students")
        for entry in roster.get(group, [])
    }
    seeds = bootstrap.get("records", [])
    seed_by_id = {entry.get("npc_id"): entry for entry in seeds}
    if len(seed_by_id) != len(seeds) or set(seed_by_id) != expected_ids:
        raise ValueError("NPC bootstrap must match the reference roster exactly and contain unique IDs")

    save = copy.deepcopy(template)
    if save.get("save_version") != "2.0.0":
        raise ValueError("SIM template must be save_version 2.0.0")
    if save.get("status") not in {"not_started", "template"}:
        raise ValueError("only an unstarted SIM template can be initialized")

    timestamp = now.isoformat(timespec="seconds")
    save["save_id"] = simulation_id
    save["status"] = "initialized"
    save["created_at"] = timestamp
    save["updated_at"] = timestamp
    save["player"]["simulation_id"] = simulation_id
    save["player"]["name"] = player["name"].strip()
    save["player"]["location_id"] = player_location
    for field in ("gender_or_pronouns", "house", "year", "heritage"):
        if field in player:
            save["player"][field] = copy.deepcopy(player[field])
    save["player"]["created_fields_pending_confirmation"] = copy.deepcopy(
        player.get("created_fields_pending_confirmation", [])
    )

    save["world_clock"].update({
        "date": now.date().isoformat(),
        "weekday": now.strftime("%A"),
        "term": None,
        "school_year": "1991-1992",
        "time": now.strftime("%H:%M"),
        "time_segment": _time_segment(now.hour),
        "weather": None,
    })

    npc_states = []
    for npc_id in sorted(expected_ids):
        state = copy.deepcopy(seed_by_id[npc_id])
        state["sim_id"] = simulation_id
        state["lifecycle_status"] = "initialized_in_sim_unknown_state"
        state["active_state_created"] = True
        state["state_initialized_at"] = timestamp
        state["current_state"]["status"] = "initialized_unknown"
        state["current_state"]["location_id"] = None
        state["current_state"]["activity"] = None
        state["current_state"]["updated_at"] = None
        # Reference knowledge remains self-only; no cross-NPC grants occur.
        # Individual schedules, goals, memories and relationship scores remain empty.
        state["schedule"] = []
        state["memory"] = []
        state["relationships"] = []
        state["inner_state"]["long_term_goals"] = []
        state["inner_state"]["short_term_goals"] = []
        npc_states.append(state)
    save["npc_states"] = npc_states

    save["simulation_context"] = {
        "simulation_id": simulation_id,
        "setting_period": "1991-1992",
        "runtime_status": "initialized",
        "clock": {
            "world_datetime": timestamp,
            "provenance": "player_custom",
            "exact_time_is_canon": False,
        },
        "npc_population": {
            "initialized_records": len(npc_states),
            "reference_roster_is_complete": False,
            "known_exact_locations": 0,
            "known_personal_schedules": 0,
        },
        "unknown_state_policy": "unknown_is_not_free; no location, activity, schedule, goal or relationship is inferred",
        "active_simulation_rules": [],
        "event_sequence": 1,
    }
    init_event_id = f"{simulation_id}-EVT-000001"
    save["event_log"] = [{
        "event_id": init_event_id,
        "world_datetime": timestamp,
        "location_id": player_location,
        "participants": [],
        "witnesses": [],
        "description": "SIM initialized from the 1991-1992 reference roster; this is a save-system event, not an in-world event.",
        "direct_consequences": [],
        "delayed_consequences": [],
        "player_knows": True,
        "npc_knowledge_sources": {},
        "source_status": "player_custom",
        "source_ids": [],
        "date_precision": "exact_player_clock",
        "duration_minutes": 0,
        "event_kind": "sim_initialization",
        "in_world": False,
    }]
    save["timeline"] = [{
        "event_id": init_event_id,
        "world_datetime": timestamp,
        "event_kind": "sim_initialization",
        "in_world": False,
    }]
    save["continuity_notes"] = list(save.get("continuity_notes", [])) + [
        "40 NPC records are instantiated, but exact positions, personal schedules, private goals and relationship values remain unknown.",
        "The reference roster is incomplete; absence from it does not mean absence from Hogwarts.",
        "The exact starting clock is player-custom and is not represented as a canon timestamp.",
    ]
    return save


def advance_simulation(save: dict[str, Any], duration_minutes: int) -> dict[str, Any]:
    """Advance the SIM clock; apply only explicit schedules without teleporting NPCs."""
    if not isinstance(save, dict) or save.get("status") not in {"initialized", "running"}:
        raise ValueError("save must be an initialized SIM")
    if type(duration_minutes) is not int or duration_minutes <= 0:
        raise ValueError("duration_minutes must be a positive integer")
    context = save.get("simulation_context")
    if not isinstance(context, dict) or context.get("runtime_status") not in {"initialized", "running"}:
        raise ValueError("save is missing an initialized simulation_context")
    current = context.get("clock", {}).get("world_datetime")
    if not isinstance(current, str):
        raise ValueError("simulation clock is missing world_datetime")

    clock = advance_clock(current, duration_minutes)
    end = datetime.fromisoformat(clock["ended_at"])
    if end.date().isoformat() > TERM_RANGE_END:
        raise ValueError("clock advance would leave the 1991-1992 scenario boundary")
    new_timestamp = end.isoformat(timespec="seconds")
    old_timestamp = current
    save["world_clock"].update({
        "date": end.date().isoformat(),
        "weekday": end.strftime("%A"),
        "time": end.strftime("%H:%M"),
        "time_segment": _time_segment(end.hour),
    })

    schedule_results = []
    for npc in save.get("npc_states", []):
        result = evaluate_npc_schedule(npc, new_timestamp, set(context.get("active_simulation_rules", [])))
        schedule_results.append(result)
        if result["status"] != "scheduled":
            continue
        scheduled_location = result.get("location_id")
        current_location = npc.get("current_state", {}).get("location_id")
        if scheduled_location is not None and current_location != scheduled_location:
            # A schedule never grants teleportation. Travel needs a separately
            # validated route and duration, which this runtime does not assume.
            result["application_status"] = "blocked_location_transition_requires_route"
            continue
        npc["current_state"]["activity"] = result.get("activity")
        npc["current_state"]["updated_at"] = new_timestamp
        npc["current_state"]["status"] = (
            "scheduled_activity_location_unknown" if scheduled_location is None
            else "scheduled_activity_at_current_location"
        )
        result["application_status"] = "applied_without_movement"

    context["clock"]["world_datetime"] = new_timestamp
    context["runtime_status"] = "running"
    sequence = int(context.get("event_sequence", 1)) + 1
    context["event_sequence"] = sequence
    event_id = f"{save['save_id']}-EVT-{sequence:06d}"
    event = {
        "event_id": event_id,
        "world_datetime": new_timestamp,
        "location_id": None,
        "participants": [],
        "witnesses": [],
        "description": f"Simulation clock advanced by {duration_minutes} minutes.",
        "direct_consequences": [],
        "delayed_consequences": [],
        "player_knows": True,
        "npc_knowledge_sources": {},
        "source_status": "simulation_rule",
        "source_ids": [],
        "date_precision": "exact_player_clock",
        "duration_minutes": duration_minutes,
        "event_kind": "world_clock_advanced",
        "in_world": False,
        "previous_world_datetime": old_timestamp,
    }
    save.setdefault("event_log", []).append(event)
    save.setdefault("timeline", []).append({
        "event_id": event_id,
        "world_datetime": new_timestamp,
        "event_kind": "world_clock_advanced",
        "in_world": False,
    })
    save["updated_at"] = new_timestamp
    return {
        "status": "advanced",
        "previous_world_datetime": old_timestamp,
        "world_datetime": new_timestamp,
        "duration_minutes": duration_minutes,
        "schedule_results": schedule_results,
        "applied_scheduled_activities": sum(
            item.get("application_status") == "applied_without_movement"
            for item in schedule_results
        ),
        "blocked_location_transitions": sum(
            item.get("application_status") == "blocked_location_transition_requires_route"
            for item in schedule_results
        ),
        "unknown_schedules": sum(item.get("status") == "unknown" for item in schedule_results),
        "event_id": event_id,
    }


def write_new_save(save: dict[str, Any], output_path: Path) -> None:
    """Write a new save without ever replacing an existing file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8") as handle:
        json.dump(save, handle, ensure_ascii=False, indent=2)
        handle.write("\\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=Path("saves/SIM-TEMPLATE.json"))
    parser.add_argument("--bootstrap", type=Path, default=Path("database/npc_state_bootstrap_1991-1992.json"))
    parser.add_argument("--roster", type=Path, default=Path("database/rosters/1991-1992.json"))
    parser.add_argument("--locations", type=Path, default=Path("database/locations.json"))
    parser.add_argument("--simulation-id", required=True)
    parser.add_argument("--world-datetime", required=True, help="Player-custom local Hogwarts clock, e.g. 1991-09-01T20:00:00")
    parser.add_argument("--player-name", required=True)
    parser.add_argument("--player-location-id")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    template = json.loads(args.template.read_text(encoding="utf-8"))
    bootstrap = json.loads(args.bootstrap.read_text(encoding="utf-8"))
    roster = json.loads(args.roster.read_text(encoding="utf-8"))
    locations = json.loads(args.locations.read_text(encoding="utf-8"))
    known_location_ids = {item["location_id"] for item in locations.get("locations", [])}
    save = initialize_simulation(
        template, bootstrap, roster,
        simulation_id=args.simulation_id,
        world_datetime=args.world_datetime,
        player={"name": args.player_name, "location_id": args.player_location_id},
        known_location_ids=known_location_ids,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(save, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": save["status"],
        "save_id": save["save_id"],
        "npc_states": len(save["npc_states"]),
        "known_npc_locations": save["simulation_context"]["npc_population"]["known_exact_locations"],
        "world_datetime": save["simulation_context"]["clock"]["world_datetime"],
        "output": str(args.output),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
