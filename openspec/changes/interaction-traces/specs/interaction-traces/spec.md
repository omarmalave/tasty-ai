## ADDED Requirements

### Requirement: Inspect interaction work
The client SHALL expose replay and current retrieval spans, provider usage, latency and redacted export for each turn.

#### Scenario: Follow-up after translation
- **WHEN** paid keyword translation precedes a local selection
- **THEN** the original turn counts the charge once and the selection counts no provider usage

#### Scenario: Failed provider response
- **WHEN** usage cannot be recovered
- **THEN** mark it unknown and retain the original recipe

#### Scenario: Export
- **WHEN** the user downloads the trace
- **THEN** no message, recipe text or credentials appear
