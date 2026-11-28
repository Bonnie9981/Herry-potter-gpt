# 1991-09-01 Opening Scene Timeline

## Scope

database/scene_timeline_1991-09-01.json records eight ordered beats from the first-years' arrival by boat through the Sorting, banquet, and Gryffindor Tower entrance in Philosopher's Stone Chapter 7.

It is a scene evidence timeline, not a complete day schedule or an active save.

## Data contract

- The date and scene order are known; exact clock times and event durations remain null.
- Named NPC IDs must exist in the 1991–1992 reference roster.
- Group membership remains explicitly incomplete where the novel does not enumerate all participants.
- Scene location observations are temporary. They do not set persistent NPC current locations.
- Movement edge IDs must match the scene's consecutive location sequence and be valid on 1991-09-01.
- The portrait password grant is scoped only to the first-year group in this scene. It is not a persistent password grant to all NPCs.
- Sorting results are checked against the year roster; no later-year house/year data is imported.

## Knowledge events

The scene includes two explicitly scoped knowledge events:
1. Harry directly observes a hook-nosed teacher looking at him and experiences pain in his scar. The observation does not identify the teacher.
2. Percy tells Harry that the teacher is Snape, the Potions teacher and Head of Slytherin.

The scene_knowledge_bridge.py script builds an ephemeral knowledge ledger using npc_knowledge.py:
- Harry receives the observation in witnessed_events.
- Percy must have a source-backed prior-knowledge record before he can report.
- Harry receives Percy's statement as heard_information / hearsay, with attribution required.
- No other first-year receives the report; no group or transitive fan-out occurs.
- The result does not create persistent NPC states or memories.

## Validation

validate_scene_timeline.py checks event order, roster membership, locations, route-edge correspondence, Sorting outcomes, knowledge-event sender/recipient scope, and non-live-state invariants.

test_scene_timeline.py and test_scene_knowledge_bridge.py cover the timeline and knowledge bridge. The isolated mechanics dry-run executes the bridge and asserts that Percy-to-Harry information remains one-to-one hearsay.
