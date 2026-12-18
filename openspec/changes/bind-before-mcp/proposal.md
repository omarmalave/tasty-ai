## Why
Render can time out scanning for a port during cold MCP startup.
## What Changes
Bind the HTTP listener before MCP initialization. Keep readiness gated on the tool and index checks.
## Impact
A failed initialization releases the listener.
