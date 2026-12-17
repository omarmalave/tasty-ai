## ADDED Requirements

### Requirement: Preserve selected source
The service SHALL translate only a selected record on explicit request and retain access to the original.

#### Scenario: Missing line or altered amount
- **WHEN** translation drops a step or changes a numeric quantity
- **THEN** reject the output and leave the source visible

#### Scenario: Valid translation
- **WHEN** all checks pass
- **THEN** show Spanish text, original source ID, usage and a way to inspect the original
