## ADDED Requirements

### Requirement: Evidence-guided delegation
The hosted chat SHALL delegate search review to a model that can change its own query in response to evidence.

#### Scenario: Retry
- **WHEN** the reviewer proposes a new focus
- **THEN** retain required terms and filters and cap review at three calls

#### Scenario: Missing duration
- **WHEN** a visitor asks for a faster meal without a limit and totals are unknown
- **THEN** explain uncertainty and offer a concrete time filter without fabricating durations

#### Scenario: Final selection
- **WHEN** a Spanish user chooses a result
- **THEN** request translation and imagery automatically and preserve the source if either fails

#### Scenario: Provider failure
- **WHEN** planning fails
- **THEN** preserve the local chat and disclose degraded behavior

#### Scenario: Optional preference with zero hits
- **WHEN** the model requests another attempt with a repeated focus after an empty result
- **THEN** drop the optional focus and retain the requested dish and cuisine
