## ADDED Requirements

### Requirement: Preserve recipe context
The chat SHALL use real indexed records and keep time constraints until explicitly removed.

#### Scenario: Missing durations
- **WHEN** a user requests under 30 minutes without verified totals
- **THEN** the chat explains the gap and offers an explicit reset of the time constraint

#### Scenario: Select after refinement
- **WHEN** a user selects the second option
- **THEN** the chat returns the second record of the latest displayed list or explains why selection is unavailable
