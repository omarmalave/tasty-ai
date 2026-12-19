# observability Specification

## Purpose

Show how each response was produced and what each request cost.

## Requirements

### Requirement: Execution traces
Activity SHALL show the ordered decisions and retrievals for each turn, distinguishing replay from fresh searches. The trace SHALL expose request latency, tokens and reported costs and flag unknown charges.

#### Scenario: Specialist retry
- **WHEN** a specialist revises an optional term and searches again
- **THEN** the execution graph shows both attempts in order

#### Scenario: Local replay
- **WHEN** a paid ingredient lookup is followed by an offline selection
- **THEN** the charge appears only on the original lookup and the selection identifies the replayed search

### Requirement: Private export
A trace export SHALL exclude message text, recipe contents, image bytes and credentials.

#### Scenario: Downloaded trace
- **WHEN** the diner exports a five-turn session
- **THEN** the JSON preserves turn order and metrics without raw messages

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [interaction-traces](../../changes/archive/2026-12-18-interaction-traces/) · `bash .agents/skills/verify-tastyai/run.sh` checks replay attribution, failed actions and the exported fields.
- [conversation-traces](../../changes/archive/2026-12-18-conversation-traces/) · `python3 -B verify_agents.py` checks the retry graph, final actions and exported execution order at two browser widths.
