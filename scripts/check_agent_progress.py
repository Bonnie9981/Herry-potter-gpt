#!/usr/bin/env python3
"""Validate the review-agent registry and internal progress board."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "tests" / "agent_review_matrix.json"
PROGRESS = ROOT / ".project-internal" / "AGENT_PROGRESS.md"
EXPECTED = {f"A{i:02d}" for i in range(1, 10)}
VALID_STATUSES = {"NOT_RUN", "IN_PROGRESS", "BLOCKED", "PASS", "PASS_WITH_NOTES", "FAIL"}

def main() -> int:
    errors: list[str] = []
    try:
        matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"Invalid agent matrix JSON: {exc}")
        return 1
    agents = matrix.get("required_agents", [])
    ids = [agent.get("id") for agent in agents]
    if set(ids) != EXPECTED:
        errors.append(f"Expected agents {sorted(EXPECTED)}, got {sorted(str(x) for x in ids)}")
    if len(ids) != len(set(ids)):
        errors.append("Agent IDs must be unique")
    for agent in agents:
        for field in ("id", "name", "scope", "deliverables", "acceptance"):
            if not agent.get(field):
                errors.append(f"{agent.get('id', 'UNKNOWN')} missing {field}")
        if agent.get("id") == "A09" and not any("all" in item.lower() for item in agent.get("scope", [])):
            errors.append("A09 must have an independent cross-project scope")
    if not set(matrix.get("statuses", [])) >= VALID_STATUSES:
        errors.append("Status vocabulary is incomplete")
    if not PROGRESS.is_file():
        errors.append("Missing internal progress board")
    else:
        progress = PROGRESS.read_text(encoding="utf-8")
        for agent_id in sorted(EXPECTED):
            if not re.search(rf"\|\s*{agent_id}\b", progress):
                errors.append(f"Progress board missing status row for {agent_id}")
        if "開局狀態：BLOCKED" not in progress:
            errors.append("Progress board must keep game start blocked until release gates pass")
    if errors:
        print("AGENT PROGRESS VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Agent registry valid: {len(agents)} roles; progress board contains all IDs.")
    print("This check validates tracking structure only; it does not claim that any agent review ran.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
