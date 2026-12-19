## ADDED Requirements

### Requirement: Invalidate stale selections
A failed ordinal SHALL prevent similarity lookup until another successful selection.

#### Scenario: Missing option
- **WHEN** the user selects the only recipe, asks for the third and requests alternatives
- **THEN** request a new selection and issue no similarity search

#### Scenario: Recovery
- **WHEN** the user corrects the ordinal
- **THEN** use the latest list and seed alternatives with the corrected ID
