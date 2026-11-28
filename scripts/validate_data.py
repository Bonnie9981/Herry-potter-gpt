#!/usr/bin/env python3
"""Validate structured provenance, NPC knowledge, location graph and save isolation."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from state_integrity import validate_npc_record, validate_inventory, validate_event_log, validate_action

ROOT = Path(__file__).resolve().parents[1]
SCAN_ROOTS = ("database", "saves", "tests", "original/global/systems/scenarios/items", "original/simulations")

def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def main() -> int:
    errors: list[str] = []
    checked = 0
    for root_name in SCAN_ROOTS:
        root = ROOT / root_name
        if root.exists():
            for path in sorted(root.rglob("*.json")):
                try:
                    read(path)
                    checked += 1
                except Exception as exc:
                    errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")

    required = [
        "database/schema.json", "database/world.json", "database/npcs.json",
        "database/locations.json", "database/magic_system.json",
        "database/simulation_modules.json", "database/talent_catalogue.json",
        "database/casting_profiles.json", "database/potion_system.json",
        "database/entity_templates.json", "database/source_registry.json",
        "database/spell_catalogue.json", "database/potion_catalogue.json",
        "database/hogwarts_reference.json", "database/location_evidence_records.json",
        "saves/SIM-TEMPLATE.json", "tests/quality_gates.json",
        "tests/agent_review_matrix.json"
    ]
    for name in required:
        if not (ROOT / name).is_file():
            errors.append(f"missing required file: {name}")

    def safe_read(name: str):
        path = ROOT / name
        return read(path) if path.exists() else {}

    talents = safe_read("database/talent_catalogue.json")
    for i, item in enumerate(talents.get("talents", [])):
        if not item.get("name") or not item.get("effect") or not item.get("does_not_grant"):
            errors.append(f"talent_catalogue.json talents[{i}] lacks name/effect/does_not_grant")

    template = safe_read("saves/SIM-TEMPLATE.json")
    if template:
        if template.get("save_id") != "SIM-NNN":
            errors.append("blank save template placeholder invalid")
        if template.get("player", {}).get("name") is not None:
            errors.append("blank save template must not contain a prefilled player name")

    world = safe_read("database/world.json")
    for key, rel in world.get("references", {}).items():
        if not (ROOT / "database" / rel).is_file():
            errors.append(f"world reference {key} does not resolve: {rel}")

    locations = safe_read("database/locations.json").get("locations", [])
    location_ids = {item.get("location_id") for item in locations}
    spatial_groups = safe_read("database/locations.json").get("spatial_groups", {})
    for i, item in enumerate(locations):
        group_id = item.get("spatial_group_id")
        if spatial_groups and group_id not in spatial_groups:
            errors.append(f"locations[{i}] has unknown spatial_group_id {group_id}")
        evidence = item.get("spatial_group_evidence", {})
        if spatial_groups and evidence.get("source_id") not in item.get("source_ids", []):
            errors.append(f"locations[{i}] spatial group evidence source_id is not attached to the location")
        for field in ("parent_id", "level", "zone_type", "connections",
                      "travel_time_estimate_minutes", "access_rules", "source_ids"):
            if field not in item:
                errors.append(f"locations[{i}] missing graph field {field}")
        for edge in item.get("connections", []):
            target = edge if isinstance(edge, str) else edge.get("target_id")
            if target and target not in location_ids:
                errors.append(f"location {item.get('location_id')} has unresolved connection {target}")

    registry = safe_read("database/source_registry.json")
    source_ids = set()
    for i, source in enumerate(registry.get("records", [])):
        source_id = source.get("source_id")
        if not source_id or source_id in source_ids:
            errors.append(f"source_registry records[{i}] missing or duplicate source_id")
        source_ids.add(source_id)
        source_path = source.get("path")
        if source_path and not (ROOT / source_path).is_file():
            errors.append(f"source_registry records[{i}] path does not resolve: {source_path}")

    for i, item in enumerate(locations):
        for source_id in item.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"locations[{i}] references unknown source_id {source_id}")

    hogwarts = safe_read("database/hogwarts_reference.json")
    for source_id in hogwarts.get("source_ids", []):
        if source_id not in source_ids:
            errors.append(f"hogwarts_reference references unknown source_id {source_id}")
    house_ids = {house.get("house_id") for house in hogwarts.get("houses", [])}
    if len(house_ids) != 4:
        errors.append("hogwarts_reference must define exactly four houses")
    ghost_ids = {ghost.get("ghost_id") for ghost in hogwarts.get("ghosts", [])}
    for house in hogwarts.get("houses", []):
        if house.get("ghost_id") not in ghost_ids:
            errors.append(f"house {house.get('house_id')} references unknown house ghost")

    for catalogue_name, id_field, collection in (
        ("database/spell_catalogue.json", "spell_id", "spells"),
        ("database/potion_catalogue.json", "potion_id", "potions"),
    ):
        catalogue = safe_read(catalogue_name)
        seen_ids = set()
        for i, entry in enumerate(catalogue.get(collection, [])):
            entry_id = entry.get(id_field)
            if not entry_id or entry_id in seen_ids:
                errors.append(f"{catalogue_name}.{collection}[{i}] missing or duplicate {id_field}")
            seen_ids.add(entry_id)
            for source_id in entry.get("source_ids", []):
                if source_id not in source_ids:
                    errors.append(f"{catalogue_name}.{collection}[{i}] references unknown source_id {source_id}")

    npcs = safe_read("database/npcs.json")
    curriculum_ref = world.get("references", {}).get("curriculum")
    if curriculum_ref:
        curriculum = safe_read("database/" + curriculum_ref)
        for source_id in curriculum.get("sources", []):
            if source_id not in source_ids:
                errors.append(f"curriculum references unknown source_id {source_id}")
    for roster_ref in npcs.get("reference_roster_refs", []):
        if not (ROOT / "database" / roster_ref).is_file():
            errors.append(f"NPC reference roster does not resolve: {roster_ref}")
    for roster_ref in npcs.get("reference_roster_refs", []):
        roster = safe_read("database/" + roster_ref)
        for group in ("staff", "students"):
            for i, person in enumerate(roster.get(group, [])):
                for source_id in person.get("source_ids", []):
                    if source_id not in source_ids:
                        errors.append(f"{roster_ref}.{group}[{i}] references unknown source_id {source_id}")

    for i, npc in enumerate(npcs.get("npc_records", [])):
        knowledge = npc.get("knowledge", {})
        entries = []
        for key in ("confirmed", "beliefs", "witnessed_events", "heard_information", "secrets"):
            entries.extend((f"{key}[{j}]", value) for j, value in enumerate(knowledge.get(key, [])))
        for label, item in entries:
            if isinstance(item, dict) and not (
                item.get("source_id") or item.get("source_person_id") or item.get("source_event_id")
            ):
                errors.append(f"npc_records[{i}].knowledge.{label} missing provenance")

    legacy = safe_read("saves/current-game.json")
    if legacy and legacy.get("save_version") == "1.0.0" and legacy.get("save_id") != "main":
        errors.append("legacy current-game fixture identity changed unexpectedly")
    if legacy:
        errors.extend(f"current-game: {error}" for error in validate_inventory(legacy.get("inventory", [])))
        errors.extend(f"current-game: {error}" for error in validate_event_log(legacy.get("event_log", [])))
    for i, npc in enumerate(npcs.get("npc_records", [])):
        errors.extend(f"npc_records[{i}]: {error}" for error in validate_npc_record(npc))
    if template.get("pending_action"):
        errors.extend(f"SIM-TEMPLATE.pending_action: {error}" for error in validate_action(template["pending_action"]))

    print(f"Validated {checked} JSON files.")
    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("JSON syntax, references, source registry, location graph fields, NPC provenance and save isolation checks passed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
