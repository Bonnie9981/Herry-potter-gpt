#!/usr/bin/env python3
"""Validate structured provenance, NPC knowledge, location graph and save isolation."""
from __future__ import annotations
import json, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCAN_ROOTS=("database","saves","tests","original/global/systems/scenarios/items","original/simulations")

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    errors=[]; checked=0
    for root_name in SCAN_ROOTS:
        root=ROOT/root_name
        if root.exists():
            for path in sorted(root.rglob("*.json")):
                try: read(path); checked+=1
                except Exception as exc: errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
    required=["database/schema.json","database/world.json","database/npcs.json","database/locations.json","database/magic_system.json","database/simulation_modules.json","database/talent_catalogue.json","database/casting_profiles.json","database/potion_system.json","database/entity_templates.json","saves/SIM-TEMPLATE.json","tests/quality_gates.json","tests/agent_review_matrix.json","database/source_registry.json"]
    for name in required:
        if not (ROOT/name).is_file(): errors.append(f"missing required file: {name}")
    def safe_read(name):
        p=ROOT/name
        return read(p) if p.exists() else {}
    talents=safe_read("database/talent_catalogue.json")
    for i,item in enumerate(talents.get("talents",[])):
        if not item.get("name") or not item.get("effect") or not item.get("does_not_grant"):
            errors.append(f"talent_catalogue.json talents[{i}] lacks name/effect/does_not_grant")
    template=safe_read("saves/SIM-TEMPLATE.json")
    if template and (template.get("save_id")!="SIM-NNN" or template.get("player",{}).get("name") is not None):
        errors.append("blank save template placeholder/player isolation invalid")
    world=safe_read("database/world.json")
    for key,rel in world.get("references",{}).items():
        if not (ROOT/"database"/rel).is_file(): errors.append(f"world reference {key} does not resolve: {rel}")
    # Every location has graph fields, but unknown values remain allowed.
    locations=safe_read("database/locations.json").get("locations",[])
    ids={x.get("location_id") for x in locations}
    for i,item in enumerate(locations):
        for field in ("parent_id","level","zone_type","connections","travel_time_estimate_minutes","access_rules","source_ids"):
            if field not in item: errors.append(f"locations[{i}] missing graph field {field}")
        for edge in item.get("connections",[]):
            target=edge if isinstance(edge,str) else edge.get("target_id")
            if target and target not in ids: errors.append(f"location {item.get('location_id')} has unresolved connection {target}")
    # Source registry records must resolve to repository files.\n    registry=safe_read("database/source_registry.json")\n    source_ids=set()\n    for i,source in enumerate(registry.get("records",[])):\n        sid=source.get("source_id")\n        if not sid or sid in source_ids: errors.append(f"source_registry records[{i}] missing or duplicate source_id")\n        source_ids.add(sid)\n        source_path=source.get("path")\n        if source_path and not (ROOT/source_path).is_file(): errors.append(f"source_registry records[{i}] path does not resolve: {source_path}")\n    # No confirmed NPC knowledge may be source-free.
    npcs=safe_read("database/npcs.json")
    for i,npc in enumerate(npcs.get("npc_records",[])):
        knowledge=npc.get("knowledge",{})
        entries=[]
        for key in ("confirmed","beliefs","witnessed_events","heard_information","secrets"):
            entries.extend((f"{key}[{j}]",x) for j,x in enumerate(knowledge.get(key,[])))
        for label,item in entries:
            if isinstance(item,dict) and not (item.get("source_id") or item.get("source_person_id") or item.get("source_event_id")):
                errors.append(f"npc_records[{i}].knowledge.{label} missing provenance")
    # Save versions must be explicit; legacy file must never be silently rewritten.
    legacy=safe_read("saves/current-game.json")
    if legacy and legacy.get("save_version")=="1.0.0" and legacy.get("save_id")!="main":
        errors.append("legacy current-game fixture identity changed unexpectedly")
    print(f"Validated {checked} JSON files.")
    if errors:
        print("VALIDATION FAILED:")
        for error in errors: print(f"- {error}")
        return 1
    print("JSON syntax, references, location graph fields, NPC provenance and save isolation checks passed.")
    return 0
if __name__=="__main__": sys.exit(main())
