# catalog Specification

## Purpose

Keep each result traceable to a recipe in the pinned RecipeNLG snapshot.

## Requirements

### Requirement: Source identity
The full build SHALL check the input snapshot, index all 2,231,142 records and retain a stable one-based row identifier and the original recipe fields.

#### Scenario: Sample and full builds
- **WHEN** the same source record appears in both indexes
- **THEN** its identifier resolves to the same original recipe

#### Scenario: Unexpected input
- **WHEN** a build receives an unexpected header or population
- **THEN** it fails before replacing the active catalog

### Requirement: Eligible meals
Search SHALL apply required ingredients, supported cuisine and diet filters and explicit time limits before presenting results. The hosted shortlist SHALL suppress duplicate titles.

#### Scenario: Dinner outside the development sample
- **WHEN** a diner requests Japanese vegetarian dishes in under 20 minutes
- **THEN** every result passes the cuisine and vegetarian checks and has a reported or labeled estimated duration below 20 minutes

#### Scenario: Broad vegetarian request
- **WHEN** a diner searches by vegetarian category alone without a time limit
- **THEN** the catalog prefers recognized meal titles and falls back to other eligible matches

### Requirement: Duration evidence
A declared total SHALL take precedence over an estimate. A single cooking step SHALL NOT count as a declared total.

#### Scenario: Unknown total
- **WHEN** instructions mention baking for 20 minutes without an overall duration
- **THEN** the source duration remains unknown

#### Scenario: Inclusive maximum
- **WHEN** a diner asks for no more than 30 minutes
- **THEN** a 30-minute dish qualifies and a dish of unknown duration does not

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [prepare-recipe-corpus](../../changes/archive/2026-12-18-prepare-recipe-corpus/) · `python3 -B -m unittest test_recipes test_catalog` checks source IDs, repeated builds and filters.
- [full-catalog](../../changes/archive/2026-12-18-full-catalog/) · `python3 -B -m unittest test_catalog.CatalogTests.test_full_index` checks the complete row count and time limits for three cuisines. This test skips without the full index.
- [source-times](../../changes/archive/2026-12-18-source-times/) · `python3 -B -m unittest test_times` checks step durations, conflicting totals, strict limits and ties.
