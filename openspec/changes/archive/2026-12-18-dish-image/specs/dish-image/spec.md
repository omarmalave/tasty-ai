## ADDED Requirements

### Requirement: Illustrate a selection
The chat SHALL require explicit action and a matching selected source ID, preserve the recipe on failure and exclude image bytes from exports.

#### Scenario: Budget too low
- **WHEN** less than ten cents of reservation capacity remain
- **THEN** refuse before contacting the image provider

#### Scenario: Image response
- **WHEN** the generated image loads
- **THEN** label it as generated and attach usage to the selection trace
