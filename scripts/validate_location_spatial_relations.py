"""Validate source-backed spatial relations without treating them as route edges."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_RELATIONS = {
    "scene_transition", "scene_traversal_sequence", "doorway_entry_via_password", "located_within", "descends_to_corridor",
    "contains_entrance_to", "shares_corridor_with_entrance_to",
    "connected_by_door_to",
}
ALLOWED_VERIFICATION = {"primary_text_inspected", "authorial_supplement_inspected"}


def validate(data: dict, locations: dict, registry: dict) -> list[str]:
    errors: list[str] = []
    location_ids = {item.get("location_id") for item in locations.get("locations", [])}
    source_types = {item.get("source_id"): item.get("source_type") for item in registry.get("records", [])}
    seen: set[str] = set()
    for index, row in enumerate(data.get("records", [])):
        label = f"records[{index}]"
        relation_id = row.get("relation_id")
        if not relation_id or relation_id in seen:
            errors.append(f"{label}: missing or duplicate relation_id")
        seen.add(relation_id)
        if row.get("from_id") not in location_ids or row.get("to_id") not in location_ids:
            errors.append(f"{label}: unresolved spatial relation endpoint")
        if row.get("relation_type") not in ALLOWED_RELATIONS:
            errors.append(f"{label}: unsupported relation_type")
        if row.get("direction") not in {"from_to", "undirected"}:
            errors.append(f"{label}: direction must be explicit")
        source_ids = row.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids:
            errors.append(f"{label}: source_ids must be a non-empty list")
        elif any(source_id not in source_types for source_id in source_ids):
            errors.append(f"{label}: unresolved source_ids")
        if not row.get("time_scope") or not row.get("evidence_summary"):
            errors.append(f"{label}: missing time_scope or evidence_summary")
        years = row.get("applicable_school_years")
        if not isinstance(years, list) or any(not isinstance(year, str) or not year.strip() for year in years):
            errors.append(f"{label}: applicable_school_years must be a list of non-empty strings (empty means undated/unassigned)")
        if row.get("verification_status") not in ALLOWED_VERIFICATION:
            errors.append(f"{label}: invalid verification_status")
        if row.get("route_authorized") is not False:
            errors.append(f"{label}: spatial relation must not authorize navigation")
        if row.get("travel_time_minutes") is not None:
            errors.append(f"{label}: spatial relation cannot invent travel time")
        if row.get("coordinates") is not None:
            errors.append(f"{label}: spatial relation cannot invent coordinates")
        if row.get("relation_type") == "shares_corridor_with_entrance_to" and not any(source_types.get(s) == "official_supplement" for s in (source_ids or [])):
            errors.append(f"{label}: shared-corridor claim requires an authorial/official supplement")
        if row.get("relation_type") == "doorway_entry_via_password" and (row.get("access_controlled") is not True or row.get("access_method") != "portrait_password"):
            errors.append(f"{label}: password-controlled doorway relation must declare its access gate")
    return errors


def main() -> int:
    data = json.loads((ROOT / "database/location_spatial_relations.json").read_text(encoding="utf-8"))
    locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
    errors = validate(data, locations, registry)
    print(f"Validated {len(data.get('records', []))} source-backed spatial relations.")
    if errors:
        print(chr(10).join(errors))
        return 1
    print("All relations preserve source provenance, year scope, unknown geometry and no-route authorization.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
