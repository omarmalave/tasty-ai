## ADDED Requirements

### Requirement: Alternative retrieval evidence
The evaluator SHALL compare both rankers with the same constraints and verify provenance.

#### Scenario: Frozen families
- **WHEN** running the local benchmark
- **THEN** report recall at three for each title family and reject missing or altered sources
