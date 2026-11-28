"""Validate navigation edges against explicit, time-scoped spatial evidence."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate(locations: dict, spatial: dict, registry: dict) -> list[str]:
    errors: list[str] = []
    location_ids = {row.get("location_id") for row in locations.get("locations", [])}
    relations = {row.get("relation_id"): row for row in spatial.get("records", [])}
    source_types = {row.get("source_id"): row.get("source_type") for row in registry.get("records", [])}
    seen_edges: set[str] = set()
    for location in locations.get("locations", []):
        from_id = location.get("location_id")
        for index, edge in enumerate(location.get("connections", [])):
            label = f"{from_id}.connections[{index}]"
            if not isinstance(edge, dict):
                errors.append(f"{label}: edge must be an object")
                continue
            edge_id = edge.get("edge_id")
            if not edge_id or edge_id in seen_edges:
                errors.append(f"{label}: missing or duplicate edge_id")
            seen_edges.add(edge_id)
            target_id = edge.get("target_id")
            if target_id not in location_ids:
                errors.append(f"{label}: unknown target_id")
            relation_id = edge.get("evidence_relation_id")
            relation = relations.get(relation_id)
            if relation is None:
                errors.append(f"{label}: missing or unknown evidence_relation_id")
            elif relation.get("from_id") != from_id or relation.get("to_id") != target_id:
                errors.append(f"{label}: route direction/endpoints do not match spatial evidence")
            source_ids = edge.get("source_ids")
            if not isinstance(source_ids, list) or not source_ids:
                errors.append(f"{label}: source_ids must be a non-empty list")
            elif any(source_id not in source_types for source_id in source_ids):
                errors.append(f"{label}: unresolved source_ids")
            if edge.get("status") == "simulation_rule":
                if "SRC-SIM-LOCATION-ROUTE-RULES" not in (source_ids or []):
                    errors.append(f"{label}: simulation_rule edge must cite simulator route rules")
                if edge.get("duration_source_status") != "simulation_rule" or not edge.get("duration_note"):
                    errors.append(f"{label}: simulation duration requires source status and note")
            duration = edge.get("duration_minutes")
            if type(duration) is not int or duration <= 0:
                errors.append(f"{label}: duration_minutes must be a positive integer")
            valid_dates = edge.get("valid_dates")
            valid_years = edge.get("valid_school_years")
            if not isinstance(valid_dates, list) or not valid_dates:
                errors.append(f"{label}: valid_dates must be explicit for scene-specific route edges")
            if not isinstance(valid_years, list) or not valid_years:
                errors.append(f"{label}: valid_school_years must be explicit")
            if relation is not None:
                if edge.get("requires_access") is True:
                    if edge.get("access_granted") is not True or not edge.get("access_note"):
                        errors.append(f"{label}: access-controlled edge requires an explicit scene-scoped access grant and note")
                    if relation.get("access_controlled") is not True:
                        errors.append(f"{label}: access grant is not supported by the spatial relation")
                relation_years = relation.get("applicable_school_years", [])
                if not relation_years:
                    errors.append(f"{label}: undated spatial evidence cannot authorize a dated route")
                elif not set(valid_years or []).issubset(set(relation_years)):
                    errors.append(f"{label}: route school-year scope exceeds spatial evidence scope")
                if relation.get("route_authorized") is not False:
                    errors.append(f"{label}: spatial evidence record must remain non-route-authorizing")
    return errors


def main() -> int:
    locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
    spatial = json.loads((ROOT / "database/location_spatial_relations.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
    errors = validate(locations, spatial, registry)
    edge_count = sum(len(row.get("connections", [])) for row in locations.get("locations", []))
    print(f"Validated {edge_count} navigation edges against spatial evidence.")
    if errors:
        print(chr(10).join(errors))
        return 1
    print("All navigation edges match directed source evidence, year scope, duration provenance and simulator route rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
