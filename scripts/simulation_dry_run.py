#!/usr/bin/env python3
"""Run an isolated mechanics smoke test; never touches a player save."""
from __future__ import annotations

import copy
import json
from pathlib import Path

try:
    from .state_integrity import (
        validate_action, validate_event_log, validate_inventory, validate_npc_record,
    )
    from .world_clock import build_action_record
    from .location_spatial_resolver import resolve_spatial_relations
    from .location_navigation import find_route
    from .scene_knowledge_bridge import build_scene_knowledge_snapshot
except ImportError:  # direct execution: python scripts/simulation_dry_run.py
    from state_integrity import validate_action, validate_event_log, validate_inventory, validate_npc_record
    from world_clock import build_action_record
    from location_spatial_resolver import resolve_spatial_relations
    from location_navigation import find_route
    from scene_knowledge_bridge import build_scene_knowledge_snapshot

ROOT = Path(__file__).resolve().parents[1]


def run_dry_run() -> dict:
    template = json.loads((ROOT / "saves" / "SIM-TEMPLATE.json").read_text(encoding="utf-8"))
    save = copy.deepcopy(template)
    save["save_id"] = "SIM-DRYRUN"
    save["status"] = "test_only"
    save["player"]["simulation_id"] = "SIM-DRYRUN"
    save["player"]["name"] = "Mechanics Test Player"
    save["player"]["location_id"] = "test-room-a"
    save["world_clock"].update({
        "date": "1991-09-01", "weekday": "Sunday", "school_year": "1991-1992",
        "time": "08:00", "time_segment": "morning",
    })

    scene_timeline = json.loads((ROOT / "database" / "scene_timeline_1991-09-01.json").read_text(encoding="utf-8"))
    if len(scene_timeline.get("events", [])) != 8 or scene_timeline.get("live_npc_states_created") is not False:
        raise AssertionError("Opening scene timeline must contain eight ordered beats and remain non-live")
    scene_knowledge = build_scene_knowledge_snapshot(scene_timeline)
    harry_knowledge = scene_knowledge["npc_knowledge"]["harry_potter"]["knowledge"]
    if len(harry_knowledge["heard_information"]) != 1 or scene_knowledge["group_broadcasts"] != 0:
        raise AssertionError("PS7 one-to-one Percy-to-Harry knowledge report failed")
    if "ron_weasley" in scene_knowledge["npc_knowledge"]:
        raise AssertionError("PS7 report must not fan out to Ron or other first-years")
    spatial_data = json.loads((ROOT / "database" / "location_spatial_relations.json").read_text(encoding="utf-8"))
    spatial_context = resolve_spatial_relations(spatial_data, save["world_clock"]["school_year"])
    spatial_ids = {item["relation"]["relation_id"] for item in spatial_context["relations"]}
    expected_spatial_ids = {"SP-REL-001", "SP-REL-002", "SP-REL-003"}
    if not expected_spatial_ids.issubset(spatial_ids):
        raise AssertionError("1991-1992 spatial evidence is missing expected first-year scene relations")
    if {"SP-REL-004", "SP-REL-005", "SP-REL-007", "SP-REL-008"} & spatial_ids:
        raise AssertionError("later-year spatial evidence leaked into the 1991-1992 dry-run")
    if spatial_context["navigation_edges_created"] != 0:
        raise AssertionError("spatial evidence resolver must never create navigation edges")
    location_data = json.loads((ROOT / "database" / "locations.json").read_text(encoding="utf-8"))
    opening_route = find_route(location_data, "entrance_hall", "great_hall", simulation_date="1991-09-01")
    if opening_route.get("route") != ["entrance_hall", "first_year_waiting_chamber", "great_hall"]:
        raise AssertionError("PS7 date-scoped opening route failed")
    if find_route(location_data, "entrance_hall", "great_hall", simulation_date="1991-09-02")["status"] != "no_verified_route":
        raise AssertionError("PS7 scene-only route leaked beyond its evidenced date")
    tower_route = find_route(location_data, "great_hall", "gryffindor_tower", simulation_date="1991-09-01")
    if tower_route.get("route") != ["great_hall", "gryffindor_portrait_entrance", "gryffindor_tower"]:
        raise AssertionError("PS7 password-gated Gryffindor Tower route failed")
    if find_route(location_data, "great_hall", "gryffindor_tower", simulation_date="1991-09-02")["status"] != "no_verified_route":
        raise AssertionError("PS7 password-gated scene route leaked beyond its evidenced date")
    arrival_route = find_route(location_data, "black_lake_boat_shore", "gryffindor_tower", simulation_date="1991-09-01")
    expected_arrival = ["black_lake_boat_shore", "underground_harbour", "castle_shadow_grass", "castle_front_steps", "castle_oak_front_door", "entrance_hall", "first_year_waiting_chamber", "great_hall", "gryffindor_portrait_entrance", "gryffindor_tower"]
    if arrival_route.get("route") != expected_arrival:
        raise AssertionError("Full PS7 first-year arrival sequence failed")
    if find_route(location_data, "black_lake_boat_shore", "gryffindor_tower", simulation_date="1991-09-02")["status"] != "no_verified_route":
        raise AssertionError("Full PS7 arrival sequence leaked beyond its evidenced date")

    event_id = "EVT-DRYRUN-001"
    action = build_action_record(
        action_id="ACT-DRYRUN-001",
        actor_id="dryrun-player",
        action_type="observe_test_object",
        start_iso="1991-09-01T08:00:00",
        duration_minutes=10,
        location_before="test-room-a",
        location_after="test-room-a",
        outcome="success",
        event_id=event_id,
        duration_source_status="simulation_rule",
    )
    event = {
        "event_id": event_id,
        "timestamp": action["ended_at"],
        "location_id": "test-room-a",
        "participants": ["dryrun-player", "dryrun-npc"],
        "summary": "Isolated dry-run event; not part of Hogwarts canon or a player timeline.",
        "source_kind": "simulation_rule",
        "action_id": action["action_id"],
    }
    npc = {
        "npc_id": "dryrun-npc",
        "knowledge": {
            "confirmed": [{
                "claim": "A test action occurred.",
                "knowledge_type": "observed",
                "source_event_id": event_id,
                "acquisition_channel": "direct_observation",
            }]
        },
        "memory": [{"memory_id": "MEM-DRYRUN-001", "event_id": event_id}],
        "schedule": [],
    }
    save["inventory"] = [{
        "item_id": "dryrun-book",
        "name": "Test Book",
        "quantity": 1,
        "holder_id": "dryrun-player",
        "location_id": None,
        "source_kind": "simulation_rule",
    }]
    save["npc_states"] = [npc]
    save["event_log"] = [event]
    save["timeline"] = [action]
    save["world_clock"]["time"] = action["ended_at"].split("T", 1)[1][:5]

    errors = []
    errors.extend(validate_inventory(save["inventory"]))
    errors.extend(validate_event_log(save["event_log"]))
    errors.extend(validate_action(action))
    errors.extend(validate_npc_record(npc))
    if errors:
        raise AssertionError("; ".join(errors))

    # Exercise the same JSON serialization boundary used by persisted saves.
    restored = json.loads(json.dumps(save, ensure_ascii=False))
    assert restored["save_id"] == "SIM-DRYRUN"
    assert restored["world_clock"]["time"] == "08:10"
    assert restored["event_log"][0]["event_id"] == event_id
    assert restored["npc_states"][0]["knowledge"]["confirmed"][0]["source_event_id"] == event_id
    assert restored["inventory"][0]["holder_id"] == "dryrun-player"
    return {
        "status": "PASS",
        "save_id": restored["save_id"],
        "clock_end": action["ended_at"],
        "event_count": len(restored["event_log"]),
        "npc_count": len(restored["npc_states"]),
        "inventory_count": len(restored["inventory"]),
        "save_round_trip": "PASS",
        "spatial_evidence_scope": "1991-1992; PASS",
        "spatial_relations_loaded": len(spatial_context["relations"]),
        "navigation_edges_created_by_resolver": spatial_context["navigation_edges_created"],
        "date_scoped_opening_route": "1991-09-01; PASS",
        "date_scoped_opening_route_minutes": opening_route["total_minutes"],
        "date_scoped_gryffindor_route": "1991-09-01; PASS",
        "gryffindor_route_minutes": tower_route["total_minutes"],
        "full_ps7_arrival_route": "1991-09-01; PASS",
        "full_ps7_arrival_route_minutes": arrival_route["total_minutes"],
        "opening_scene_timeline": "8 ordered beats; non-live; PASS",
        "scene_knowledge_bridge": "Percy-to-Harry one-to-one; hearsay; no fan-out; PASS",
        "scope": "mechanics-only; synthetic locations and entities; no canon claims",
    }


if __name__ == "__main__":
    print(json.dumps(run_dry_run(), ensure_ascii=False, indent=2))
