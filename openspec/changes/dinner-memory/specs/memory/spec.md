## ADDED Requirements
### Requirement: Explicit recall
The app SHALL let a diner replace or erase saved filters and separately recall or forget liked meals on the same browser.
#### Scenario: A different minute limit
- **WHEN** a user saves a vegetarian search under 20 minutes and starts another chat
- **THEN** the saved search can be resumed with the original bound
#### Scenario: Stale episode
- **WHEN** a stored choice now points to another meal
- **THEN** recall fails before translation or illustration
### Requirement: Bounded discovery
Specialist review SHALL preserve mandatory criteria and stop within three distinct retrievals.
#### Scenario: Repeated optional term
- **WHEN** the specialist proposes the same search again
- **THEN** retrieval stops without repeating it
