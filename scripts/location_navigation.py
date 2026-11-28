"""Evidence-gated route finding for the Hogwarts location graph."""
from __future__ import annotations

import heapq
from datetime import date
from typing import Any

TRUSTED_EDGE_STATUSES = {"verified", "canon_confirmed", "simulation_rule", "player_custom"}


def _edge_is_usable(edge: Any, known_ids: set[str], simulation_date: str | None = None) -> tuple[bool, str]:
    if not isinstance(edge, dict):
        return False, "edge_must_be_object"
    target = edge.get("target_id")
    if target not in known_ids:
        return False, "unknown_target"
    status = edge.get("status")
    if status not in TRUSTED_EDGE_STATUSES:
        return False, "edge_status_not_trusted"
    valid_dates = edge.get("valid_dates")
    if valid_dates is not None:
        if not isinstance(valid_dates, list) or not valid_dates or any(not isinstance(day, str) or not day.strip() for day in valid_dates):
            return False, "invalid_edge_date_scope"
        if simulation_date is None:
            return False, "edge_date_scope_required"
        try:
            for day in valid_dates:
                date.fromisoformat(day)
        except ValueError:
            return False, "invalid_edge_date_scope"
        if simulation_date is None:
            return False, "edge_date_scope_required"
        try:
            date.fromisoformat(simulation_date)
        except ValueError:
            return False, "invalid_simulation_date"
        if simulation_date not in valid_dates:
            return False, "edge_date_scope_mismatch"
        if status == "simulation_rule" and (edge.get("duration_source_status") != "simulation_rule" or not edge.get("duration_note")):
            return False, "simulation_duration_provenance_missing"
    duration = edge.get("duration_minutes")
    if type(duration) is not int or duration <= 0:
        return False, "invalid_duration"
    source_ids = edge.get("source_ids")
    if not isinstance(source_ids, list):
        return False, "source_ids_must_be_list"
    if not source_ids or any(not isinstance(source_id, str) or not source_id.strip() for source_id in source_ids):
        return False, "edge_missing_provenance"
    if edge.get("is_moving_staircase") and edge.get("movement_state") not in {"aligned", "confirmed"}:
        return False, "moving_staircase_alignment_unknown"
    if edge.get("closed") is True:
        return False, "edge_closed"
    if edge.get("closed") not in (None, False, True):
        return False, "edge_closure_unknown"
    if edge.get("requires_access") and edge.get("access_granted") is not True:
        return False, "access_not_confirmed"
    if edge.get("requires_access") not in (None, False, True):
        return False, "access_requirement_unknown"
    return True, "usable"


def audit_location_graph(location_data: dict, simulation_date: str | None = None) -> dict:
    locations = location_data.get("locations", [])
    ids = {item.get("location_id") for item in locations if isinstance(item, dict)}
    errors = []
    warnings = []
    edge_count = 0
    usable_count = 0
    for item in locations:
        if not isinstance(item, dict):
            errors.append("location_record_not_object")
            continue
        source_id = item.get("location_id")
        for index, edge in enumerate(item.get("connections", [])):
            edge_count += 1
            usable, reason = _edge_is_usable(edge, ids, simulation_date)
            if usable:
                usable_count += 1
            elif reason in {"edge_status_not_trusted", "moving_staircase_alignment_unknown", "edge_closed", "access_not_confirmed", "edge_date_scope_required", "edge_date_scope_mismatch"}:
                warnings.append({"from": source_id, "index": index, "reason": reason})
            else:
                errors.append({"from": source_id, "index": index, "reason": reason})
    return {
        "location_count": len(locations),
        "edge_count": edge_count,
        "usable_edge_count": usable_count,
        "errors": errors,
        "warnings": warnings,
        "route_graph_ready": usable_count > 0 and not errors,
        "simulation_date": simulation_date,
    }


def find_route(location_data: dict, origin_id: str, destination_id: str, simulation_date: str | None = None) -> dict:
    """Find the least-time directed path using only explicit, trusted edges."""
    locations = location_data.get("locations", [])
    by_id = {item.get("location_id"): item for item in locations if isinstance(item, dict)}
    if origin_id not in by_id or destination_id not in by_id:
        return {"status": "unknown_location", "route": [], "total_minutes": None}
    if origin_id == destination_id:
        return {"status": "already_there", "route": [origin_id], "total_minutes": 0}

    queue = [(0, origin_id, [origin_id])]
    best = {origin_id: 0}
    while queue:
        elapsed, current, path = heapq.heappop(queue)
        if elapsed != best.get(current):
            continue
        if current == destination_id:
            return {"status": "route_found", "route": path, "total_minutes": elapsed, "simulation_date": simulation_date}
        item = by_id[current]
        for edge in item.get("connections", []):
            usable, _ = _edge_is_usable(edge, set(by_id), simulation_date)
            if not usable:
                continue
            target = edge["target_id"]
            next_elapsed = elapsed + edge["duration_minutes"]
            if next_elapsed < best.get(target, float("inf")):
                best[target] = next_elapsed
                heapq.heappush(queue, (next_elapsed, target, path + [target]))
    return {
        "status": "no_verified_route",
        "route": [],
        "total_minutes": None,
        "reason": "No directed path exists using explicit trusted edges and the supplied date scope; spatial proximity and shared groups are not routes.",
        "simulation_date": simulation_date,
    }
