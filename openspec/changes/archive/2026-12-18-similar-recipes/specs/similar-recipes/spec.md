## ADDED Requirements

### Requirement: Find alternatives
The chat SHALL exclude the selected source and preserve ingredient, time, conflict and title filters when ranking alternatives.

#### Scenario: Choose again
- **WHEN** a user requests similar dishes then selects the first
- **THEN** resolve the new list and exclude the seed

#### Scenario: No selection
- **WHEN** a user requests alternatives without a current selection
- **THEN** explain the prerequisite without querying vectors
