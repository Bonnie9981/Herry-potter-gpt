#!/usr/bin/env python3
"""Explicit, loss-minimizing migration of a legacy 1.0.0 save to 2.0.0.

The source file is never modified. Ambiguous legacy fields are retained under
legacy_fields instead of being guessed into the new schema.
"""
from __future__ import annotations
import argparse, copy, json, re
from pathlib import Path

def migrate_v1_to_v2(source: dict, simulation_id: str) -> dict:
    if source.get("save_version") != "1.0.0":
        raise ValueError("Only save_version 1.0.0 is supported by this migration.")
    if not re.fullmatch(r"SIM-[0-9]{3,}", simulation_id):
        raise ValueError("simulation_id must look like SIM-001.")
    player=copy.deepcopy(source.get("player") or {})
    world=copy.deepcopy(source.get("world_clock") or {})
    known_top={"save_id","save_version","created_at","updated_at","player","world_clock",
               "inventory","class_progress","relationships","quest_flags","event_log",
               "pending_changes","continuity_notes","status"}
    known_player={"name","pronouns","house","year","attributes","location_id","condition"}
    result={
      "save_id":simulation_id,"save_version":"2.0.0",
      "status":source.get("status","not_started"),
      "created_at":source.get("created_at"),"updated_at":source.get("updated_at"),
      "provenance_policy":"Migrated from 1.0.0; unmapped legacy fields are preserved, not inferred.",
      "player":{
        "simulation_id":simulation_id,"name":player.get("name"),
        "gender_or_pronouns":player.get("pronouns"),"house":player.get("house"),
        "year":player.get("year"),"basic_abilities":{},
        "location_id":player.get("location_id"),
        "condition":{"legacy_condition":player.get("condition")},
        "knowledge":[],"skills":[],"talents":[],"pets":[],"personality":[],
        "known_information":[],"player_ooc_information":[],
        "created_fields_pending_confirmation":[]
      },
      "world_clock":{
        "date":world.get("date"),"weekday":world.get("weekday"),
        "term":world.get("term"),"school_year":None,
        "time":world.get("time"),"time_segment":None,"weather":None
      },
      "world_state":{"location_states":[],"active_events":[],"house_points":{},
                     "economy":{"currency":None,"balance":None,"ledger":[]}},
      "inventory":copy.deepcopy(source.get("inventory",[])),
      "spells":[],"potions":[],
      "class_progress":copy.deepcopy(source.get("class_progress",[])),
      "relationships":copy.deepcopy(source.get("relationships",[])),
      "npc_states":[],"quests":copy.deepcopy(source.get("quest_flags",{})),
      "event_log":copy.deepcopy(source.get("event_log",[])),
      "timeline":[],"pending_changes":copy.deepcopy(source.get("pending_changes",[])),
      "continuity_notes":copy.deepcopy(source.get("continuity_notes",[])),
      "pending_action":None,
      "legacy_fields":{
        "top_level":{k:copy.deepcopy(v) for k,v in source.items() if k not in known_top},
        "player":{k:copy.deepcopy(v) for k,v in player.items() if k not in known_player},
        "world_clock":{k:copy.deepcopy(v) for k,v in world.items() if k not in {"date","time","weekday","term"}},
        "player_attributes":copy.deepcopy(player.get("attributes",{})),
        "quest_flags_original_type":type(source.get("quest_flags",{})).__name__
      },
      "migration":{"from_version":"1.0.0","to_version":"2.0.0",
                   "source_save_id":source.get("save_id"),
                   "simulation_id":simulation_id,
                   "loss_policy":"No original field is deleted; ambiguous values remain in legacy_fields."}
    }
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    parser.add_argument("--simulation-id",required=True)
    args=parser.parse_args()
    source=json.loads(args.source.read_text(encoding="utf-8"))
    migrated=migrate_v1_to_v2(source,args.simulation_id)
    args.destination.parent.mkdir(parents=True,exist_ok=True)
    args.destination.write_text(json.dumps(migrated,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Migrated {args.source} -> {args.destination}; original left untouched.")
if __name__=="__main__": main()
