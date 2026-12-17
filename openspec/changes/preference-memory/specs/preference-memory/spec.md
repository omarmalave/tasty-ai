## ADDED Requirements

### Requirement: Remember an explicit search
Chat SHALL persist only a confirmed normalized preset, reuse it on request and allow deletion.

#### Scenario: Resume a previous search
- **WHEN** a user saves a bilingual search and starts a fresh chat
- **THEN** the browser shows an optional preset and reuse performs one local search with the same filters and language

#### Scenario: Forget preferences
- **WHEN** the user removes the preset
- **THEN** reloading the same browser no longer offers it

#### Scenario: Invalid preset
- **WHEN** a preset is corrupt, oversized or provided after the first turn
- **THEN** reject it without relaxing constraints or sending provider requests
