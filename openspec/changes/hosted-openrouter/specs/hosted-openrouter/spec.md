## ADDED Requirements

### Requirement: Gate hosted provider actions
The service SHALL restrict paid routes to authenticated same-origin requests with an explicit server key.

#### Scenario: Missing key
- **WHEN** no server key is set
- **THEN** hide and reject provider actions

#### Scenario: Unknown or excessive usage
- **WHEN** provider usage is unavailable or the reservation exceeds the project threshold
- **THEN** reject the paid action and preserve local search
