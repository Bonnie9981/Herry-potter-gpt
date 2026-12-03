"""Resolve time-scoped spatial evidence without converting it into navigation edges."""
from __future__ import annotations

from typing import Any


def resolve_spatial_relations(
    data: dict,
    school_year: str | None,
    from_id: str | None = None,
    to_id: str | None = None,
) -> dict:
    """Return evidence-backed spatial context applicable to a school year.

    Undated authorial supplements may be returned as explicitly undated context.
    This resolver never creates routes, durations, coordinates, or access grants.
    """
    if not isinstance(school_year, str) or not school_year.strip():
        return {
            "status": "school_year_required",
            "school_year": school_year,
            "relations": [],
            "navigation_edges_created": 0,
        }

    results: list[dict[str, Any]] = []
    for row in data.get("records", []):
        if from_id is not None and row.get("from_id") != from_id:
            continue
        if to_id is not None and row.get("to_id") != to_id:
            continue
        years = row.get("applicable_school_years", [])
        if years:
            if school_year not in years:
                continue
            temporal_status = "applies_to_school_year"
        else:
            temporal_status = "undated_source_not_year_confirmed"
        results.append({
            "relation": row,
            "temporal_status": temporal_status,
            "route_authorized": False,
        })

    return {
        "status": "resolved" if results else "no_matching_spatial_evidence",
        "school_year": school_year,
        "relations": results,
        "navigation_edges_created": 0,
    }
