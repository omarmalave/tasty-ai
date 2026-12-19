## ADDED Requirements

### Requirement: Compare reported durations
The application SHALL report a winner only when both source totals are known and unequal.

#### Scenario: Strict limit
- **WHEN** the user requests less than 30 minutes
- **THEN** exclude missing totals and values of 30 minutes or more without dropping prior filters

#### Scenario: Missing duration
- **WHEN** only one source total is known
- **THEN** show it without naming a winner

#### Scenario: Equal totals
- **WHEN** both totals match
- **THEN** report a tie
