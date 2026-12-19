## ADDED Requirements
### Requirement: Confirm preference extraction
The hosted chat SHALL offer a browser-local preference only for supported affirmative personal statements. It SHALL require explicit confirmation before writing or replacing a preference.
#### Scenario: One dinner and a lasting preference
- **WHEN** the diner says "Soy vegetariana y hoy quiero una cena japonesa en menos de 20 minutos"
- **THEN** the proposed save includes vegetarian only and the current search keeps its other constraints
#### Scenario: No consent
- **WHEN** the diner dismisses or ignores a proposal
- **THEN** existing preferences remain unchanged
#### Scenario: Temporary request
- **WHEN** the diner requests a vegetarian meal for tonight or mentions a guest's diet
- **THEN** no preference is proposed

### Requirement: Broad recall
For category-only searches without a deadline the hosted catalog SHALL prioritize recognized meal titles while retaining a fallback.
#### Scenario: Vegetarian profile
- **WHEN** the diner reuses a vegetarian preference
- **THEN** matching main dishes appear before generic side dishes
