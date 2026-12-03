# NPC 知識事件引擎

## Scope
This module records knowledge only after a concrete perception or explicit person-to-person report. It is not a world-knowledge broadcaster and does not infer who was present from a scene's participant list.

## Event observation
The caller must first resolve sensory access (position, line of sight, audibility, attention, obstruction, and timing). It then passes only that NPC's perceived claims to `apply_observation`. Each claim is attached to the event ID and timestamp. Other participants receive nothing unless their own perception list contains a claim.

## Person-to-person report
`deliver_report` transfers one claim from one sender to one recipient during one delivery event. The sender must already possess the claim. The recipient stores it as reported/hearsay, never as verified fact. There is no automatic group or transitive propagation.

Secret claims are rejected unless the caller explicitly authorizes that specific disclosure. Even after authorized disclosure, the recipient receives a recipient-scoped report and cannot repeat it onward without a separate authorization.

## Narration gate
`knowledge_access` returns an epistemic framing:
- recorded source knowledge,
- hearsay with attribution required,
- belief/inference,
- restricted secret,
- unknown (cannot reference).

The narrator must preserve that framing. A report may be repeated as “Alice told me …”; it may not be narrated as objective truth without independent verification.

## Deliberate non-goals
- No automatic line-of-sight or sound simulation yet.
- No secret holder list is invented by this module.
- No event participants are assumed to perceive every event detail.
- No NPC receives facts merely because they exist in a database.
