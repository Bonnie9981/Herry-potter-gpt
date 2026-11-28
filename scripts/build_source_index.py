#!/usr/bin/env python3
"""Build a deterministic line-level index from migrated catalogue entries to repo source files.

This index points to the project's retained source notes, not directly to book pages.
Unmatched names are preserved as unresolved; no chapter/page is guessed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def locate(name: str, paths: list[str]) -> list[dict]:
    hits = []
    token = re.compile(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", re.IGNORECASE)
    for relative in paths:
        path = ROOT / relative
        if not path.is_file():
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if token.search(line):
                hits.append({
                    "path": relative,
                    "line": line_number,
                    "excerpt": line.strip()[:240],
                    "locator_type": "project_source_line",
                })
    return hits


def main() -> int:
    registry = load_json("database/source_registry.json")
    source_paths = {row["source_id"]: row.get("path") for row in registry.get("records", [])}
    report = {
        "schema_version": "1.0.0",
        "generated_from": [
            "database/source_registry.json",
            "database/spell_catalogue.json",
            "database/potion_catalogue.json",
        ],
        "scope_note": (
            "Line locators refer to retained project source notes only. They are not book chapter/page "
            "citations and do not independently prove canon. Unmatched entries remain unresolved."
        ),
        "catalogues": {},
        "summary": {},
    }
    totals = {"entries": 0, "matched": 0, "unmatched": 0}
    for relative, collection, id_field in (
        ("database/spell_catalogue.json", "spells", "spell_id"),
        ("database/potion_catalogue.json", "potions", "potion_id"),
    ):
        catalogue = load_json(relative)
        rows = []
        for entry in catalogue.get(collection, []):
            paths = []
            for source_id in entry.get("source_ids", []):
                path = source_paths.get(source_id)
                if path and path not in paths:
                    paths.append(path)
            names = [entry.get("name", "")] + entry.get("source_aliases", [])
            hits = []
            for source_name in names:
                hits.extend(locate(source_name, paths))
            # Keep one hit per file/line when aliases overlap.
            hits = list({(hit["path"], hit["line"]): hit for hit in hits}.values())
            rows.append({
                id_field: entry.get(id_field),
                "name": entry.get("name"),
                "source_ids": entry.get("source_ids", []),
                "matches": hits,
                "resolution": "matched_project_source" if hits else "unresolved_in_retained_source",
            })
            totals["entries"] += 1
            totals["matched" if hits else "unmatched"] += 1
        report["catalogues"][collection] = rows
    report["summary"] = totals
    output = ROOT / "build" / "catalogue-source-index.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Catalogue source index: {totals['matched']}/{totals['entries']} entries matched "
        f"to retained project source lines; {totals['unmatched']} explicitly unresolved. "
        "No book chapter/page locators inferred."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
