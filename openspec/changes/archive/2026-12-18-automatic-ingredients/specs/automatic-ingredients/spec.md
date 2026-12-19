## ADDED Requirements

### Requirement: Automatic ingredient input
The chat SHALL translate recognized ingredient lists without a provider toggle.

#### Scenario: Ingredient request
- **WHEN** an ingredient list is submitted with translation available
- **THEN** translate only the ingredients and preserve accounting inside the trace

#### Scenario: Other messages
- **WHEN** the visitor selects an option or asks for dietary restrictions
- **THEN** do not call the translator
