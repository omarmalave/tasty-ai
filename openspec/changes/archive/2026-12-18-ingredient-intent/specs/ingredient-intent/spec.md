## ADDED Requirements

### Requirement: Translate only ingredients
The service SHALL accept bounded ingredient terms and reject invalid responses or exhausted funds.

#### Scenario: New ingredient pair
- **WHEN** a user submits salmon and broccoli in Spanish
- **THEN** return English terms, usage and latency for local retrieval without sending the recipe corpus

#### Scenario: Insufficient budget
- **WHEN** another reservation would exceed the local cap
- **THEN** reject the request before contacting OpenRouter
