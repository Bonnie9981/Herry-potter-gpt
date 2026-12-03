"""Build an ephemeral, scene-scoped knowledge snapshot from explicit PS7 knowledge events."""
from __future__ import annotations

from typing import Any

try:
    from .npc_knowledge import apply_observation, deliver_report, knowledge_access
except ImportError:
    from npc_knowledge import apply_observation, deliver_report, knowledge_access


def build_scene_knowledge_snapshot(timeline: dict) -> dict:
    """Apply only explicitly authored observations and one-to-one reports.

    This returns a temporary knowledge ledger. It does not create live NPC
    states, persistent memories, or any omniscient/group knowledge broadcast.
    """
    states: dict[str, dict[str, Any]] = {}

    def state_for(npc_id: str) -> dict[str, Any]:
        if npc_id not in states:
            states[npc_id] = {"npc_id": npc_id, "knowledge": {
                "confirmed": [], "beliefs": [], "witnessed_events": [],
                "heard_information": [], "secrets": [],
            }}
        return states[npc_id]

    for event in timeline.get("events", []):
        for knowledge_event in event.get("knowledge_events", []):
            event_record = {
                "event_id": knowledge_event.get("source_event_id"),
                "world_datetime": None,
            }
            if knowledge_event.get("type") == "direct_observation":
                observer = state_for(knowledge_event["observer_npc_id"])
                apply_observation(observer, event_record, [{
                    "claim": knowledge_event["claim"],
                    "acquisition_channel": "direct_observation",
                    "confidence": 1.0,
                }])
            elif knowledge_event.get("type") == "direct_report":
                sender = state_for(knowledge_event["sender_npc_id"])
                recipient = state_for(knowledge_event["recipient_npc_id"])
                precondition = knowledge_event.get("sender_precondition", {})
                if precondition.get("known_before_delivery") is not True or precondition.get("claim") != knowledge_event.get("claim"):
                    raise ValueError("direct report lacks matching sender prior knowledge")
                if not precondition.get("source_ids"):
                    raise ValueError("sender prior knowledge requires source_ids")
                sender["knowledge"]["confirmed"].append({
                    "knowledge_id": precondition.get("knowledge_id", f"SEED-{event_record['event_id']}-{sender['npc_id']}"),
                    "claim": precondition["claim"],
                    "knowledge_type": "known_from_reference",
                    "source_type": "book_primary_source",
                    "source_ids": precondition["source_ids"],
                    "source_locator": precondition.get("source_locator"),
                    "verification_status": "source_backed",
                })
                deliver_report(sender, recipient, knowledge_event["claim"], event_record)
            else:
                raise ValueError(f"unsupported knowledge event type: {knowledge_event.get('type')}")

    report_claims = [
        item["claim"]
        for state in states.values()
        for item in state["knowledge"]["heard_information"]
    ]
    access = {}
    for npc_id, state in states.items():
        for claim in report_claims:
            access[f"{npc_id}:{claim}"] = knowledge_access(state, claim)
    return {
        "status": "ephemeral_scene_knowledge_ready",
        "scene_id": timeline.get("scene_id"),
        "npc_knowledge": states,
        "knowledge_access": access,
        "persistent_state_created": False,
        "group_broadcasts": 0,
        "transitive_reports": 0,
    }
