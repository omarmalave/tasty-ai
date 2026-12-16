## ADDED Requirements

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
