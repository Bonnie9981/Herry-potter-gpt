#!/usr/bin/env python3
"""Print a conservative audit of the current Hogwarts location graph."""
from __future__ import annotations

import json
from pathlib import Path

from location_navigation import audit_location_graph

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    data = json.loads((ROOT / "database/locations.json").read_text(encoding="utf-8"))
    result = audit_location_graph(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
