# dataset-profiling Specification

## Purpose

Measure RecipeNLG completeness, timing evidence and retrieval feasibility before selecting a corpus.

## Requirements

### Requirement: Account for every record
The profiler SHALL report input identity, total rows, parse failures, missing fields, exact duplicates and distributions of steps, ingredients, text length and sources.

#### Scenario: Duplicates cross batch boundaries
- **WHEN** a fixture contains two identical valid rows in different batches and one malformed row
- **THEN** the report counts three rows, one parse failure and one redundant valid row

### Requirement: Measure coverage honestly
The profiler SHALL report ingredient diversity, ingredient agreement with instructions and NER, near-duplicate estimates, and explicit time and yield coverage with denominators and sampling details.

#### Scenario: Only a step duration is present
- **WHEN** a recipe says "Bake for 20 minutes" and gives no total time or yield
- **THEN** the report counts both total time and yield as unknown

### Requirement: Estimate indexing volume offline
The profiler SHALL report token percentiles for a selected tokenizer or mark token estimates unavailable.

#### Scenario: No tokenizer selected
- **WHEN** a run has no configured tokenizer
- **THEN** the report includes character lengths and marks token estimates unavailable

### Requirement: Record provenance and usage evidence
The report SHALL identify the snapshot by URL, revision, size, digest and schema and cite the terms reviewed for analysis, demo display and redistribution.

#### Scenario: License metadata is absent
- **WHEN** the source is public and no applicable permission can be verified for a use
- **THEN** that use is marked unresolved with the sources checked

### Requirement: Separate duration and yield evidence
The profiler SHALL distinguish preparation, cooking, resting, step and total times, report ambiguous and absent totals separately and distinguish servings from item yields.

#### Scenario: Components and item yield only
- **WHEN** a recipe says "Prep 5 minutes, cook 10 minutes, rest 5 minutes. Makes 12 cookies."
- **THEN** the three components and item yield are counted while total time and servings remain unknown

#### Scenario: Conflicting totals
- **WHEN** a recipe gives both 20 and 40 minutes as total time
- **THEN** its total is ambiguous and it is excluded from the under-30 count

### Requirement: Measure joint coverage
The report SHALL separate cuisine and dietary claims, hints, conflicts and unknowns. It SHALL show individual and cumulative counts against one distinct complete recipe denominator and report dinner wording separately.

#### Scenario: A strict time boundary and a duplicate
- **WHEN** three complete distinct recipes have unconflicted Italian and low-carb title claims and total times of 25 minutes, 30 minutes and unknown respectively, and the first appears twice
- **THEN** the joint count before filtering time is 3 of 3 and the under-30 count is 1 of 3

#### Scenario: Weak ingredient evidence
- **WHEN** a recipe has Italian seasoning, no cuisine or diet claim and no obvious high-carb ingredient
- **THEN** seasoning is a hint and neither claim counts toward the intersection

#### Scenario: No complete recipes
- **WHEN** the denominator is zero
- **THEN** the report shows zero candidates and an unavailable rate

### Requirement: Verify scan cost and completeness
Each run SHALL report wall time, peak resident memory, throughput, environment, batch size and row reconciliation. Only complete runs with equivalent results SHALL support performance comparisons.

#### Scenario: Batch size changes
- **WHEN** the same snapshot and seed are processed at two batch sizes
- **THEN** valid plus malformed rows equal input rows, valid rows equal distinct plus redundant valid rows, and counts and sampled IDs agree across runs

#### Scenario: Interrupted scan
- **WHEN** a run ends before all records are processed
- **THEN** the run is marked incomplete and excluded from full-scan comparisons

## Verification

- [explore-recipenlg](../../changes/archive/2026-12-16-explore-recipenlg/) · `python3 -B -m unittest test_profile_recipes` checks row reconciliation, duplicate handling, duration ambiguity and incomplete scans.
