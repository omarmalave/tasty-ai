## ADDED Requirements

### Requirement: Keep the initial language
The chat SHALL preserve the first supported language across turns and merge translated ingredients without reissuing historical paid calls.

#### Scenario: Mixed languages
- **WHEN** an English dinner request is followed by a Spanish comparison
- **THEN** the comparison is in English

#### Scenario: Translated follow-up
- **WHEN** a user explicitly translates another ingredient
- **THEN** keep earlier filters, clear consent and select from the updated list locally
