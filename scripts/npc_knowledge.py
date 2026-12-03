"""Event-driven, perspective-limited NPC knowledge updates.

Only explicit per-NPC observations and explicit person-to-person reports
create knowledge. World facts are never broadcast to every NPC.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


KNOWLEDGE_GROUPS = ("confirmed", "beliefs", "witnessed_events", "heard_information", "secrets")


def _knowledge(npc: dict) -> dict:
    knowledge = npc.setdefault("knowledge", {})
    for group in KNOWLEDGE_GROUPS:
        knowledge.setdefault(group, [])
    return knowledge


def _find_claim(npc: dict, claim: str) -> tuple[str, dict] | None:
    for group in KNOWLEDGE_GROUPS:
        for item in _knowledge(npc)[group]:
            if isinstance(item, dict) and item.get("claim") == claim:
                return group, item
    return None


def apply_observation(npc: dict, event: dict, observed_claims: list[dict]) -> list[dict]:
    """Record only claims explicitly perceived by this NPC in this event.

    Callers must calculate visibility/hearing/attention first and pass only
    details this NPC could actually perceive. Event participants are not
    automatically treated as witnesses to every event detail.
    """
    event_id = event.get("event_id")
    if not event_id:
        raise ValueError("observation event requires event_id")
    if not isinstance(observed_claims, list):
        raise TypeError("observed_claims must be a list")

    knowledge = _knowledge(npc)
    created = []
    for index, observation in enumerate(observed_claims):
        if not isinstance(observation, dict) or not observation.get("claim"):
            raise ValueError("each observation requires a non-empty claim")
        is_secret = bool(observation.get("is_secret", False))
        disclosure_conditions = list(observation.get("disclosure_conditions", []))
        if is_secret and not disclosure_conditions:
            raise ValueError("observed secret requires explicit disclosure_conditions")
        confidence = observation.get("confidence")
        if confidence is not None and (isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1):
            raise ValueError("confidence must be between 0 and 1")

        item = {
            "knowledge_id": f"OBS-{event_id}-{npc.get('npc_id', 'unknown')}-{index + 1}",
            "claim": observation["claim"],
            "knowledge_type": "observed",
            "source_type": "event",
            "source_event_id": event_id,
            "acquired_at": event.get("world_datetime"),
            "acquisition_channel": observation.get("acquisition_channel", "direct_observation"),
            "confidence": confidence,
            "verification_status": "unverified",
            "is_secret": is_secret,
            "disclosure_conditions": disclosure_conditions,
            "disclosure_scope": observation.get("disclosure_scope", "private"),
        }
        target = "secrets" if is_secret else "witnessed_events"
        knowledge[target].append(item)
        created.append(deepcopy(item))
    return created


def deliver_report(
    sender: dict,
    recipient: dict,
    claim: str,
    delivery_event: dict,
    *,
    authorized_secret_disclosure: bool = False,
) -> dict:
    """Deliver one explicit report to one recipient; no group or transitive fan-out."""
    event_id = delivery_event.get("event_id")
    if not event_id:
        raise ValueError("delivery event requires event_id")
    source = _find_claim(sender, claim)
    if source is None:
        raise PermissionError("sender does not possess this claim")
    source_group, source_item = source
    is_secret = source_group == "secrets" or bool(source_item.get("is_secret"))
    if is_secret and not authorized_secret_disclosure:
        raise PermissionError("secret disclosure is not authorized for this delivery")

    item = {
        "knowledge_id": f"RPT-{event_id}-{sender.get('npc_id', 'unknown')}-{recipient.get('npc_id', 'unknown')}",
        "claim": claim,
        "knowledge_type": "reported",
        "source_type": "person",
        "source_person_id": sender.get("npc_id"),
        "source_event_id": event_id,
        "acquired_at": delivery_event.get("world_datetime"),
        "acquisition_channel": "direct_report",
        "confidence": None,
        "verification_status": "unverified",
        "is_secret": is_secret,
        "disclosure_conditions": (
            ["recipient was explicitly told in this delivery event; further disclosure requires separate authorization"]
            if is_secret else []
        ),
        "disclosure_scope": "recipient_only",
        "reported_from_knowledge_id": source_item.get("knowledge_id"),
    }
    _knowledge(recipient)["heard_information"].append(item)
    return deepcopy(item)


def knowledge_access(npc: dict, claim: str) -> dict:
    """Return the epistemic framing the narrator must preserve for a claim."""
    found = _find_claim(npc, claim)
    if found is None:
        return {"can_reference": False, "epistemic_status": "unknown", "claim": claim}

    group, item = found
    if group == "heard_information" or item.get("knowledge_type") == "reported":
        status = "hearsay"
        attribution_required = True
    elif group == "beliefs" or item.get("knowledge_type") in {"belief", "inferred", "rumor"}:
        status = "belief_or_inference"
        attribution_required = False
    elif group == "secrets" or item.get("is_secret"):
        status = "restricted_secret"
        attribution_required = True
    else:
        status = "known_from_recorded_source"
        attribution_required = False

    return {
        "can_reference": True,
        "epistemic_status": status,
        "attribution_required": attribution_required,
        "is_secret": bool(item.get("is_secret", False)),
        "disclosure_scope": item.get("disclosure_scope", "unknown"),
        "source_person_id": item.get("source_person_id"),
        "source_event_id": item.get("source_event_id"),
        "claim": claim,
    }
