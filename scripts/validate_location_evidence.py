"""Validate claim-level Hogwarts location evidence without promoting secondary maps to canon."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate(data: dict, locations: dict, registry: dict) -> list[str]:
    errors = []
    location_ids = {item.get("location_id") for item in locations.get("locations", [])}
    source_types = {item.get("source_id"): item.get("source_type") for item in registry.get("records", [])}
    source_ids = set(source_types)
    seen = set()
    for index, record in enumerate(data.get("records", [])):
        label = f"records[{index}]"
        claim_id = record.get("claim_id")
        if not claim_id or claim_id in seen:
            errors.append(f"{label}: missing or duplicate claim_id")
        seen.add(claim_id)
        if not record.get("claim"):
            errors.append(f"{label}: missing claim text")
        if not record.get("entity_ids") or any(x not in location_ids for x in record.get("entity_ids", [])):
            errors.append(f"{label}: missing or unresolved entity_ids")
        if not record.get("source_ids") or any(x not in source_ids for x in record.get("source_ids", [])):
            errors.append(f"{label}: missing or unresolved source_ids")
        referenced_types = {source_types.get(source_id) for source_id in record.get("source_ids", [])}
        if record.get("source_type") not in referenced_types:
            errors.append(f"{label}: source_type does not match referenced source registry")
        if record.get("source_type") == "secondary_reference" and record.get("verification_status") == "canon_confirmed":
            errors.append(f"{label}: secondary reference cannot independently establish canon")
        if record.get("route_usable") is True and not referenced_types.issubset({"book_primary_source", "official_supplement"}):
            errors.append(f"{label}: non-primary evidence cannot directly authorize a canon route")
        if record.get("verification_status") not in {"verified", "partially_verified", "unverified", "conflict", "not_applicable"}:
            errors.append(f"{label}: invalid verification_status")
        if record.get("route_usable") not in (True, False):
            errors.append(f"{label}: route_usable must be explicit boolean")
        if not record.get("time_scope"):
            errors.append(f"{label}: missing time_scope")
    return errors


def main() -> int:
    evidence = json.loads((ROOT / "database/location_evidence_records.json").read_text(encoding="utf-8"))
    locations = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
    errors = validate(evidence, locations, registry)
    print(f"Validated {len(evidence.get('records', []))} location evidence records.")
    if errors:
        print("\n".join(errors))
        return 1
    print("Location evidence provenance, entity links, time scopes and route gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
