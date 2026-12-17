## ADDED Requirements

### Requirement: Review before display
The specialist SHALL preserve filters and search at most twice while excluding flagged conflicts and soup ingredient-only matches.

#### Scenario: Sparse first page
- **WHEN** the first three hits contain a rejected dish
- **THEN** expand depth once, return up to three eligible dishes and expose both attempts

#### Scenario: Combined preferences
- **WHEN** the user requests Italian chicken soup under 30 minutes then removes the time limit
- **THEN** keep cuisine, chicken and soup filters active
