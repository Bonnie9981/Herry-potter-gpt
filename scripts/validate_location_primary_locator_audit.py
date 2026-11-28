"""Validate chapter-locator audit without treating locator discovery as primary-text verification."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_LOCATOR_STATUS = {
    "candidate_locator_found",
    "candidate_locators_found",
    "partial_location_locator_only",
    "no_primary_locator_found",
    "later_year_locators_found",
    "methodological_not_a_novel_claim",
}


def validate(audit: dict, evidence: dict, registry: dict) -> list[str]:
    errors: list[str] = []
    evidence_ids = {row.get("claim_id") for row in evidence.get("records", [])}
    registry_types = {row.get("source_id"): row.get("source_type") for row in registry.get("records", [])}
    seen: set[str] = set()
    rows = audit.get("records", [])
    for index, row in enumerate(rows):
        label = f"records[{index}]"
        claim_id = row.get("claim_id")
        if not claim_id or claim_id in seen:
            errors.append(f"{label}: missing or duplicate claim_id")
        seen.add(claim_id)
        if claim_id not in evidence_ids:
            errors.append(f"{label}: claim_id does not exist in location evidence")
        if row.get("locator_status") not in ALLOWED_LOCATOR_STATUS:
            errors.append(f"{label}: invalid locator_status")
        if row.get("primary_text_checked") is not False:
            errors.append(f"{label}: locator audit must not claim primary text was independently checked")
        if row.get("route_authorized") is not False:
            errors.append(f"{label}: locator audit cannot authorize a route")
        source_ids = row.get("candidate_primary_sources", [])
        if any(source_id not in registry_types for source_id in source_ids):
            errors.append(f"{label}: unresolved candidate source")
        if any(registry_types.get(source_id) not in {"book_primary_source", "official_supplement"} for source_id in source_ids):
            errors.append(f"{label}: candidate sources must be book_primary_source or official_supplement records")
        locator_sources = {
            source_id
            for locator in row.get("chapter_locators", [])
            for source_id in [locator.get("source_id")]
            if source_id
        }
        if locator_sources and not locator_sources.issubset(set(source_ids)):
            errors.append(f"{label}: chapter locator source is not declared as a candidate primary source")
        for locator_index, locator in enumerate(row.get("chapter_locators", [])):
            if not locator.get("book") or not locator.get("title") or not locator.get("supports"):
                errors.append(f"{label}.chapter_locators[{locator_index}]: incomplete locator")
            chapter = locator.get("chapter")
            if chapter is not None and (not isinstance(chapter, int) or chapter < 1):
                errors.append(f"{label}.chapter_locators[{locator_index}]: chapter must be a positive integer or null")
        if row.get("locator_status") == "no_primary_locator_found" and row.get("chapter_locators"):
            errors.append(f"{label}: no-primary-locator record cannot contain chapter locators")
        if row.get("locator_status") == "methodological_not_a_novel_claim" and row.get("chapter_locators"):
            errors.append(f"{label}: methodological record cannot contain chapter locators")
        if not row.get("target_year_applicability") or not row.get("disposition"):
            errors.append(f"{label}: missing temporal applicability or disposition")
    if seen != evidence_ids:
        errors.append("audit must contain exactly one row for every location evidence claim")
    return errors


def main() -> int:
    audit = json.loads((ROOT / "database/location_primary_locator_audit.json").read_text(encoding="utf-8"))
    evidence = json.loads((ROOT / "database/location_evidence_records.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "database/source_registry.json").read_text(encoding="utf-8"))
    errors = validate(audit, evidence, registry)
    print(f"Audited {len(audit.get('records', []))} chapter-locator records.")
    if errors:
        print("\n".join(errors))
        return 1
    print("Chapter locator coverage, source types, temporal boundaries and route-authorization gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
