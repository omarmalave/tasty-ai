## ADDED Requirements
### Requirement: Startup search
The service SHALL probe the index with a selective search before serving traffic.
#### Scenario: Cold index
- **WHEN** the preview process starts
- **THEN** it requests one match for ribollita through MCP and rejects an empty result
