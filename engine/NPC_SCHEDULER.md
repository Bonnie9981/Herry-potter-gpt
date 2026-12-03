# NPC 日程解析器

`scripts/npc_scheduler.py` evaluates explicit schedule entries for one NPC and one world timestamp.

## Rules
- Empty or unverified schedules return `unknown`, not `free`.
- Only `verified`, `canon_confirmed`, `simulation_rule`, and `player_custom` entries are eligible. Verified/canon-confirmed entries require source IDs. A `simulation_rule` entry must carry a `rule_id` and that ID must appear in the SIM `simulation_context.active_simulation_rules`; merely storing a rule never activates it.
- Supported recurrence is `once`, `daily`, and `weekly`; exceptions suppress a matching date.
- A selected entry may return a location only if that entry explicitly contains one.
- Equal-priority overlaps return `conflict`; the engine never silently chooses one.
- This parser does not invent personal timetables. The current 1991–1992 NPC bootstrap has empty personal schedules, so results remain unknown until evidence or an explicit simulation rule is added.

## Known limitations
- Overnight shifts are not supported yet.
- Travel time and route reachability are not checked; location graph integration remains required.
- Recurrence is a simulation data format, not a claim about canon schedules.
- Runtime passes only the current SIM's activated rule IDs to the resolver; an inactive or unidentified simulation rule is rejected and the result remains unknown.
