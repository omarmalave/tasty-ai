## ADDED Requirements

### Requirement: Choose after comparison
The chat SHALL keep the ranked recipes selectable after a comparison without an extra retrieval for the comparison itself.

#### Scenario: Known totals
- **WHEN** a user compares the short recipes and clicks the second option
- **THEN** open the ten-minute recipe

#### Scenario: Unknown totals
- **WHEN** neither total is available
- **THEN** preserve the choices and allow time refinement without declaring a winner
