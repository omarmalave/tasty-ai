## ADDED Requirements

### Requirement: Limit recipe reads
The chat SHALL use a read-only MCP tool with a maximum of 24 results and preserve filters, seed and unknown durations.

#### Scenario: Invalid limit
- **WHEN** a client requests 25 results
- **THEN** the tool rejects the call

#### Scenario: Replayed selection
- **WHEN** a user selects from a previous search
- **THEN** the trace distinguishes replayed calls from current retrieval without exposing user text
