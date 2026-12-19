## ADDED Requirements
### Requirement: Content-based enrichment
The catalog SHALL apply the same timing and eligibility rules to equivalent input regardless of source ordinal.
#### Scenario: Reordered import
- **WHEN** identical dishes occupy different rows
- **THEN** their time, estimate flag, cuisine, diet and priority agree
#### Scenario: Missing duration
- **WHEN** a recipe lacks a supported total and an applicable estimation rule
- **THEN** a time-limited request excludes it
### Requirement: Relative time
The assistant SHALL preserve meal constraints and tighten the time limit when a diner asks for a faster alternative to a dish of known duration.
#### Scenario: Short meal
- **WHEN** the diner wants something faster than a 15-minute dish
- **THEN** every new suggestion takes less than 15 minutes
#### Scenario: Compare existing options
- **WHEN** the diner asks which of two choices is faster
- **THEN** the existing order and identities are preserved
