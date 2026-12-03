"""Reusable invariants for NPC knowledge, schedules, inventory and event history."""
from __future__ import annotations
from datetime import datetime
import math
import re

TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
KNOWN_KINDS = {"observed", "heard", "reported", "inferred", "belief", "rumor", "unknown"}

def validate_npc_record(npc: dict) -> list[str]:
    errors=[]
    npc_id=npc.get("npc_id","<unknown>")
    knowledge=npc.get("knowledge",{})
    for group in ("confirmed","beliefs","witnessed_events","heard_information","secrets"):
        for index,item in enumerate(knowledge.get(group,[])):
            if not isinstance(item,dict):
                errors.append(f"{npc_id}.{group}[{index}] must be a structured object")
                continue
            kind=item.get("knowledge_type","unknown")
            has_claim=bool(item.get("claim"))
            has_source=any(item.get(k) for k in ("source_id","source_person_id","source_event_id","source_document_id"))
            if kind not in KNOWN_KINDS:
                errors.append(f"{npc_id}.{group}[{index}] has invalid knowledge_type")
            if has_claim and kind != "unknown" and not has_source:
                errors.append(f"{npc_id}.{group}[{index}] has no knowledge provenance")
            if has_claim and kind != "unknown" and not any(item.get(k) for k in ("acquisition_channel","source_type")):
                errors.append(f"{npc_id}.{group}[{index}] has no acquisition channel")
            if kind=="inferred" and not item.get("inference_basis"):
                errors.append(f"{npc_id}.{group}[{index}] inference has no basis")
            confidence=item.get("confidence")
            if confidence is not None and (isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0 <= confidence <= 1):
                errors.append(f"{npc_id}.{group}[{index}] confidence must be between 0 and 1")
            if group=="secrets" or item.get("is_secret"):
                if not item.get("is_secret") or not item.get("disclosure_conditions"):
                    errors.append(f"{npc_id}.{group}[{index}] secret lacks disclosure conditions")
    for index,memory in enumerate(npc.get("memory",[])):
        if not isinstance(memory,dict):
            errors.append(f"{npc_id}.memory[{index}] must be a structured object")
            continue
        if not memory.get("event_id") and not memory.get("source_kind"):
            errors.append(f"{npc_id}.memory[{index}] has neither event nor source kind")
    schedule=npc.get("schedule",[])
    for index,entry in enumerate(schedule):
        if not isinstance(entry,dict):
            errors.append(f"{npc_id}.schedule[{index}] must be a structured object")
            continue
        start,end=entry.get("start"),entry.get("end")
        if not start or not end or not TIME_RE.match(start) or not TIME_RE.match(end):
            errors.append(f"{npc_id}.schedule[{index}] has invalid HH:MM time")
            continue
        if start>=end:
            errors.append(f"{npc_id}.schedule[{index}] end must be after start")
    for i,left in enumerate(schedule):
        if not isinstance(left,dict) or not TIME_RE.match(str(left.get("start",""))) or not TIME_RE.match(str(left.get("end",""))):
            continue
        for j,right in enumerate(schedule[i+1:],i+1):
            if not isinstance(right,dict) or not left.get("day_pattern") or left.get("day_pattern") == "unknown" or left.get("day_pattern")!=right.get("day_pattern"):
                continue
            if not TIME_RE.match(str(right.get("start",""))) or not TIME_RE.match(str(right.get("end",""))):
                continue
            if max(left["start"],right["start"]) < min(left["end"],right["end"]):
                errors.append(f"{npc_id}.schedule[{i}] overlaps schedule[{j}] on {left.get('day_pattern')}")
    return errors

def validate_inventory(items: list[dict]) -> list[str]:
    errors=[]
    seen=set()
    for index,item in enumerate(items):
        item_id=item.get("item_id")
        if item_id and item_id in seen:
            errors.append(f"duplicate item_id {item_id}")
        if item_id: seen.add(item_id)
        quantity=item.get("quantity",1)
        if isinstance(quantity,bool) or not isinstance(quantity,(int,float)) or not math.isfinite(quantity) or quantity<0:
            errors.append(f"inventory[{index}] has invalid quantity")
        if item.get("holder_id") and item.get("location_id"):
            errors.append(f"inventory[{index}] has both holder_id and location_id")
    return errors

def validate_event_log(events: list[dict]) -> list[str]:
    errors=[]
    seen=set()
    for index,event in enumerate(events):
        event_id=event.get("event_id")
        if not event_id:
            errors.append(f"event_log[{index}] missing event_id")
        elif event_id in seen:
            errors.append(f"duplicate event_id {event_id}")
        else:
            seen.add(event_id)
    return errors

def validate_action(action: dict) -> list[str]:
    errors=[]
    duration=action.get("duration_minutes")
    if duration is not None and (type(duration) is not int or duration<0):
        errors.append("duration_minutes must be a non-negative integer or null")
    start,end=action.get("started_at"),action.get("ended_at")
    if start and end and duration is not None:
        try:
            delta=(datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()/60
            if delta!=duration: errors.append("action duration does not match start/end timestamps")
        except ValueError:
            errors.append("action timestamps must be ISO-8601")
    if action.get("outcome") and not action.get("event_id"):
        errors.append("resolved action must reference an event_id")
    return errors
