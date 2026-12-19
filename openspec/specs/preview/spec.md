# preview Specification

## Purpose

Serve local recipe search behind a password and enable hosted model calls only when configured.

## Requirements

### Requirement: Protected requests
The service SHALL require a valid host and credentials for every request except the health probe and check the origin of POST requests.

#### Scenario: Public health probe
- **WHEN** a monitoring client calls GET /health without credentials
- **THEN** the server returns a minimal health response without any recipe or account data

#### Scenario: Cross-origin submission
- **WHEN** an authenticated user submits a POST from a different origin
- **THEN** the server rejects it before invoking a tool or model

### Requirement: Provider access
Hosted model routes SHALL require a server key, a successful usage check and enough reservation capacity for each paid attempt.

#### Scenario: No key
- **WHEN** the service starts without an OpenRouter key
- **THEN** authenticated local search remains available and the server rejects provider actions

#### Scenario: Unknown usage
- **WHEN** the provider usage request times out
- **THEN** the server makes no billable inference request

#### Scenario: Failed attempt
- **WHEN** a reserved request fails
- **THEN** the local ledger retains the reservation

### Requirement: Service readiness
The server SHALL check its configuration before binding the port, bind before starting MCP and verify the catalog before accepting requests.

#### Scenario: Failed tool startup
- **WHEN** the tool connection fails after binding
- **THEN** the listener closes without serving traffic

#### Scenario: Missing index
- **WHEN** the one-result search for ribollita through MCP returns nothing
- **THEN** startup fails before the request loop begins

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [protected-preview](../../changes/archive/2026-12-18-protected-preview/) · `python3 -B -m unittest test_preview.PreviewTests` checks invalid credentials, host and origin restrictions.
- [hosted-openrouter](../../changes/archive/2026-12-18-hosted-openrouter/) · `python3 -B -m unittest test_preview.PreviewTests.test_usage test_intent` checks the remote usage guard and local reservations.
- [bind-before-mcp](../../changes/archive/2026-12-18-bind-before-mcp/) · `python3 -B -m unittest test_preview.StartupTests` verifies that a failed connection releases the bound port.
- [bound-startup-search](../../changes/archive/2026-12-18-bound-startup-search/) probes the active index through MCP. The startup probe must find a match.

```sh
python3 -B - <<'PYTHON'
from chat import application
with application(0) as server:
    assert server.find("ribollita", limit=1)
PYTHON
```
