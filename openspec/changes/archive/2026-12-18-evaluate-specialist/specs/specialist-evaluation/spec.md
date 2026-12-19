## ADDED Requirements

### Requirement: Check specialist decisions
The evaluation SHALL report source hits per query and keep paid judgments separate from deterministic checks.

#### Scenario: Dish mismatch
- **WHEN** a soup result is a dip or bread bowl
- **THEN** the specialist rejects it and can expand once with the same filters

#### Scenario: Unverified winner
- **WHEN** a synthetic response invents a fastest option
- **THEN** the judgment check fails if the evaluator accepts it
