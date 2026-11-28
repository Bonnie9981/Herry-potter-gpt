"""Conservative scene perception resolver.

This module does not calculate geometry, acoustics, distance, or attention.
It accepts explicit, per-observer sensory evidence and fails closed whenever
any required condition is unknown or contradictory.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def _is_explicit_true(value: Any) -> bool:
    return value is True


def _claim_is_perceived(claim: dict) -> tuple[bool, str]:
    modality = claim.get("modality")
    if modality not in {"sight", "hearing"}:
        return False, "unsupported_or_missing_modality"

    required_common = ("attention_confirmed", "timing_overlap_confirmed")
    for field in required_common:
        if not _is_explicit_true(claim.get(field)):
            return False, f"{field}_not_confirmed"

    if modality == "sight":
        if not _is_explicit_true(claim.get("line_of_sight_clear")):
            return False, "line_of_sight_not_confirmed_clear"
        if claim.get("visual_obstruction") is not False:
            return False, "visual_obstruction_not_ruled_out"
    else:
        if not _is_explicit_true(claim.get("audibility_confirmed")):
            return False, "audibility_not_confirmed"
        if claim.get("sound_obstruction") is not False:
            return False, "sound_obstruction_not_ruled_out"

    confidence = claim.get("confidence")
    if confidence is not None and (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        return False, "invalid_confidence"
    if claim.get("is_secret") and not claim.get("disclosure_conditions"):
        return False, "secret_disclosure_conditions_missing"

    return True, "perception_conditions_explicitly_satisfied"


def resolve_scene_perception(event: dict, observer_evidence: list[dict]) -> dict:
    """Resolve explicit sensory evidence into per-NPC observed claims.

    Evidence format:
      {"npc_id": "x", "claims": [{"claim": "...", "modality": "sight",
       "attention_confirmed": true, "timing_overlap_confirmed": true,
       "line_of_sight_clear": true, "visual_obstruction": false}]}

    Hearing uses audibility_confirmed=true and sound_obstruction=false.
    No position, participant, proximity, or location inference is performed.
    """
    event_id = event.get("event_id")
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("event requires a non-empty event_id")
    if not isinstance(observer_evidence, list):
        raise TypeError("observer_evidence must be a list")

    resolved: dict[str, list[dict]] = {}
    rejected: list[dict] = []
    seen_observers: set[str] = set()

    for observer_index, evidence in enumerate(observer_evidence):
        if not isinstance(evidence, dict):
            raise ValueError("each observer evidence entry must be an object")
        npc_id = evidence.get("npc_id")
        if not isinstance(npc_id, str) or not npc_id.strip():
            raise ValueError("each observer evidence entry requires npc_id")
        if npc_id in seen_observers:
            raise ValueError(f"duplicate observer evidence for {npc_id}")
        seen_observers.add(npc_id)
        claims = evidence.get("claims")
        if not isinstance(claims, list):
            raise ValueError(f"claims for {npc_id} must be a list")

        resolved[npc_id] = []
        for claim_index, claim in enumerate(claims):
            if not isinstance(claim, dict) or not isinstance(claim.get("claim"), str) or not claim["claim"].strip():
                raise ValueError("each sensory claim requires non-empty claim text")
            accepted, reason = _claim_is_perceived(claim)
            if accepted:
                resolved[npc_id].append({
                    "claim": claim["claim"],
                    "acquisition_channel": "direct_observation" if claim["modality"] == "sight" else "direct_hearing",
                    "confidence": claim.get("confidence"),
                    "is_secret": bool(claim.get("is_secret", False)),
                    "disclosure_conditions": deepcopy(claim.get("disclosure_conditions", [])),
                    "evidence": {
                        "modality": claim["modality"],
                        "observer_id": npc_id,
                        "event_id": event_id,
                        "evidence_status": "explicit_inputs_only",
                    },
                })
            else:
                rejected.append({
                    "npc_id": npc_id,
                    "claim_index": claim_index,
                    "claim": claim["claim"],
                    "reason": reason,
                })

    return {
        "event_id": event_id,
        "status": "resolved_with_explicit_evidence",
        "observations_by_npc": resolved,
        "rejected_claims": rejected,
        "limitations": [
            "No geometric line-of-sight or distance calculation is performed.",
            "No acoustic propagation or audibility calculation is performed.",
            "No attention, timing, or obstruction state is inferred.",
            "Missing or non-true evidence fails closed; event participation alone grants no knowledge.",
        ],
    }
