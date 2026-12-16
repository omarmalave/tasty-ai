## ADDED Requirements

### Requirement: Retrieve traceable recipes
Search SHALL return only indexed source records and preserve requested title constraints.

#### Scenario: Sparse combined evidence
- **WHEN** Italian and low-carb evidence are both requested
- **THEN** only titles with both cues qualify and conflicts stay visible

#### Scenario: Unsupported timing
- **WHEN** an elapsed time limit is required without verified totals
- **THEN** no candidate qualifies
