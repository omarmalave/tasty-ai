## Why

The specialist needs a bounded, reusable read interface independent of database access and provider secrets.

## What Changes

Use the official MCP Python SDK over stdio for retrieval. Display search spans per chat request, including replay.

## Capabilities

### New Capabilities

- `recipe-tools` — A read-only recipe search tool for chat.

## Impact

A private child process, no network listener. The CLI keeps direct access for baseline comparisons.
