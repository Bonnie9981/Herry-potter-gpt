# Location Spatial Relations and Resolver

## Purpose

`database/location_spatial_relations.json` stores source-backed relationships between named spaces. `scripts/location_spatial_resolver.py` filters those relationships by simulation school year.

This layer is deliberately separate from `database/locations.json` navigation `connections`.

## Contract

- Every relation has explicit endpoints, source IDs, a verification status, and a time scope.
- `applicable_school_years` controls whether a novel scene can inform a particular simulation year.
- An empty `applicable_school_years` list means the source is undated. The resolver may return it as `undated_source_not_year_confirmed` context; it must not silently promote it to a dated fact.
- `route_authorized` must remain false. The resolver never creates a navigation edge, travel time, coordinate, door-access grant, or movement event.
- A scene transition records what characters did in a specific passage; it is not a measured map adjacency or proof of a universally available route.
- A relation from a later school year is excluded from an earlier simulation year.

## Current coverage

Eight records cover:
- 1991–1992: the first-year waiting chamber, the movement into the Great Hall, and the Potions classroom's dungeon setting (PS7–PS8).
- 1992–1993: the Slytherin common room's underground setting and concealed stone entrance (CS12).
- 1994–1995: the Entrance Hall descent to the kitchen corridor, the kitchens' fruit-painting entrance, and the Great Hall antechamber (GF17/GF21).
- Undated authorial supplement: the Hufflepuff common-room entrance shares a corridor with the kitchens.

## Usage

Call `resolve_spatial_relations(data, school_year, from_id=None, to_id=None)` before narrating a spatial fact. A result with no matching evidence means the relationship remains unknown. Do not use this resolver as a pathfinder; route planning remains the responsibility of `location_navigation.py` and requires separately authorized directed edges with supported durations.

## Validation

`scripts/validate_location_spatial_relations.py` checks source provenance, endpoints, time scope, and the no-route/no-duration/no-coordinate invariants. `tests/test_location_spatial_resolver.py` verifies temporal isolation and ensures the resolver never creates navigation edges.
