## ADDED Requirements
### Requirement: Consistent language and constraints
The assistant SHALL preserve the opening language and carry forward explicit constraints.
#### Scenario: Lower carb chicken
- **WHEN** an English Italian chicken dinner request is followed by fewer carbs
- **THEN** the search retains chicken and Italian, adds low carb, ignores generic meal words and answers in English
### Requirement: Inspectable routes
Activity SHALL draw each turn from recorded execution and export its ordered steps without raw messages.
#### Scenario: Specialist retries
- **WHEN** the specialist revises an optional term
- **THEN** the graph shows both retrieval attempts in order
### Requirement: Session regression
The evaluation suite SHALL check multi-turn outcomes and support independent model judgments.
#### Scenario: Wrong choice
- **WHEN** the final source differs from the selected option
- **THEN** the deterministic check fails regardless of the judge
