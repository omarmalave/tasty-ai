## ADDED Requirements

### Requirement: Rehearse the demo
The rehearsal SHALL check five turns, latest-list selection, source contents and redacted trace accounting.

#### Scenario: Offline rehearsal
- **WHEN** the default script runs
- **THEN** the selected record matches SQLite and the trace contains five successful chat actions without provider calls

#### Scenario: Optional illustration
- **WHEN** the operator requests a live dish image
- **THEN** the selection contains one decoded illustration and one matching provider charge
