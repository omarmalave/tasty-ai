## Why

Provider costs and specialist retries appear in separate UI fragments. A single record per turn makes slow requests and retries easier to diagnose.

## What Changes

Group search, replay, ingredient lookup and translation spans in a browser-local trace with a redacted JSON export.

## Capabilities

### New Capabilities

- `interaction-traces` — Inspect per-turn work and known charges.

## Impact

No new dependencies or storage. The provider ledger remains authoritative.
