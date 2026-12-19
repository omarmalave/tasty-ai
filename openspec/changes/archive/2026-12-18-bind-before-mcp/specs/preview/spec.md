## ADDED Requirements
### Requirement: Listener startup
The service SHALL bind its configured port before MCP initialization and serve requests only after readiness checks.
#### Scenario: Tool connection fails
- **WHEN** MCP cannot initialize
- **THEN** the bound listener closes without serving a request
