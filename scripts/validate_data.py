#!/usr/bin/env python3
"""Validate JSON data, simulation isolation, and core reference integrity."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_ROOTS = ("database", "saves", "tests", "original/global/systems/scenarios/items", "original/simulations")

def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)

def main() -> int:
    errors: list[str] = []
    checked = 0
    for root_name in SCAN_ROOTS:
        root = ROOT / root_name
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.json")):
            try:
                load_json(path)
                checked += 1
            except Exception as exc:  # report exact source path
                errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")

    # Required structured indexes.
    required = [
        "database/schema.json",
        "database/world.json",
        "database/npcs.json",
        "database/locations.json",
        "database/magic_system.json",
        "database/simulation_modules.json",
        "database/talent_catalogue.json",
        "database/casting_profiles.json",
        "database/potion_system.json",
        "database/entity_templates.json",
        "saves/SIM-TEMPLATE.json",
        "tests/quality_gates.json",
    ]
    for name in required:
        if not (ROOT / name).is_file():
            errors.append(f"missing required file: {name}")

    # Every talent entry must have an explicit effect and non-grant boundary.
    talent_path = ROOT / "database/talent_catalogue.json"
    if talent_path.exists():
        data = load_json(talent_path)
        for index, item in enumerate(data.get("talents", [])):
            if not item.get("name") or not item.get("effect") or not item.get("does_not_grant"):
                errors.append(f"talent_catalogue.json talents[{index}] lacks name/effect/does_not_grant")

    # Ensure SIM-001 is isolated from the blank template.
    template_path = ROOT / "saves/SIM-TEMPLATE.json"
    if template_path.exists():
        template = load_json(template_path)
        if template.get("save_id") != "SIM-NNN":
            errors.append("saves/SIM-TEMPLATE.json must retain placeholder save_id SIM-NNN")
        if template.get("player", {}).get("name") is not None:
            errors.append("blank save template must not contain a prefilled player name")

    # Validate that world indexes point to files that exist.
    world_path = ROOT / "database/world.json"
    if world_path.exists():
        world = load_json(world_path)
        for key, rel in world.get("references", {}).items():
            target = ROOT / "database" / rel
            if not target.is_file():
                errors.append(f"database/world.json reference {key} does not resolve: {rel}")

    print(f"Validated {checked} JSON files.")
    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("All JSON syntax, required files, talent entries, save isolation, and world references passed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
