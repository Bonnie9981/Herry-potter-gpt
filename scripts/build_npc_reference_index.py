#!/usr/bin/env python3
"""Build a reproducible, line-level source index for the 1991-92 NPC roster."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def locate_aliases(aliases: list[str], source_path: str) -> list[dict]:
    path = ROOT / source_path
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    hits = []
    for alias in aliases:
        if not alias:
            continue
        for number, line in enumerate(lines, 1):
            if alias in line:
                hits.append({
                    "alias": alias,
                    "path": source_path,
                    "line": number,
                    "excerpt": line.strip(),
                })
    unique = {(hit["path"], hit["line"]): hit for hit in hits}
    return list(unique.values())


def build_index() -> dict:
    roster = read_json("database/rosters/1991-1992.json")
    registry = read_json("database/source_registry.json")
    sources = {row["source_id"]: row for row in registry["records"]}
    entries = []
    for group in ("staff", "students"):
        for person in roster[group]:
            hits = []
            source_checks = []
            for source_id in person.get("source_ids", []):
                source = sources.get(source_id)
                if not source or not source.get("path"):
                    source_checks.append({
                        "source_id": source_id,
                        "status": "source_path_unavailable",
                    })
                    continue
                found = locate_aliases(person.get("source_aliases", []), source["path"])
                hits.extend(found)
                source_checks.append({
                    "source_id": source_id,
                    "path": source["path"],
                    "status": "matched" if found else "no_alias_match",
                })
            entries.append({
                "npc_id": person["npc_id"],
                "name": person["name"],
                "roster_group": group,
                "source_ids": person.get("source_ids", []),
                "source_aliases": person.get("source_aliases", []),
                "source_checks": source_checks,
                "locators": hits,
                "status": "matched" if hits else "unresolved",
            })
    matched = sum(row["status"] == "matched" for row in entries)
    return {
        "schema_version": "1.0.0",
        "roster_id": roster["roster_id"],
        "locator_kind": "project_source_line",
        "scope_note": "Locates names in the repository's own roster source documents; it does not independently verify book canon, full biographies, or completeness of the school roster.",
        "summary": {
            "total_npcs": len(entries),
            "matched_npcs": matched,
            "unresolved_npcs": len(entries) - matched,
            "matched_locators": sum(len(row["locators"]) for row in entries),
        },
        "entries": entries,
    }


if __name__ == "__main__":
    result = build_index()
    output = ROOT / "build" / "npc-reference-index.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))
    if result["summary"]["unresolved_npcs"]:
        unresolved = [row["npc_id"] for row in result["entries"] if row["status"] != "matched"]
        print("Unresolved NPC IDs: " + ", ".join(unresolved))
