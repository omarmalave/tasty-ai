## Why
Ranking 305,644 chicken matches on a cold disk can exhaust the MCP deadline before the server accepts requests.
## What Changes
Use ribollita, with 98 matches in the pinned catalog, for the one-result startup check.
## Impact
The MCP timeout and interactive queries remain unchanged.
