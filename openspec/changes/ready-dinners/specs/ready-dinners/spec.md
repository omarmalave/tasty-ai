## ADDED Requirements

### Requirement: Ready dinner
The assistant SHALL return faster alternatives under retained cuisine and diet constraints and label estimates.

#### Scenario: Faster Italian dinner
- **WHEN** a Spanish user asks for something faster after low-carb Italian suggestions
- **THEN** retrieve shorter options with labeled times and Spanish titles

#### Scenario: Selection
- **WHEN** a Spanish user selects an option
- **THEN** validate and translate before responding without rendering an English draft

#### Scenario: Inclusive limit
- **WHEN** the user asks for no more than 30 minutes
- **THEN** allow 30 but exclude longer or unknown totals
