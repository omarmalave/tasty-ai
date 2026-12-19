# recipe-tools Specification

## Purpose

Provide one bounded, read-only recipe search interface for the orchestrator and other MCP clients.

## Requirements

### Requirement: Read-only search
The MCP server SHALL expose search_recipes, validate arguments before reading SQLite and return at most 24 matches. The client supplies search terms and filters rather than SQL.

#### Scenario: Invalid depth
- **WHEN** a client requests 25 matches
- **THEN** the tool returns an error

#### Scenario: Filtered replay
- **WHEN** a client supplies the same filters and selected source ID as a direct search
- **THEN** both searches return the same recipes in the same order

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [mcp-search](../../changes/archive/2026-12-18-mcp-search/) · `python3 -B -m unittest test_recipe_tools` checks argument rejection and MCP parity with the local index.
