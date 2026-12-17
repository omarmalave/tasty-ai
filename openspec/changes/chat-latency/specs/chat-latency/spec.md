## ADDED Requirements

### Requirement: Chat measurement
The harness SHALL check the five offline turns and measure browser-visible timing on one host.

#### Scenario: Paired run
- **WHEN** the pinned and current chats run in alternating order
- **THEN** report first contentful paint and per-turn medians at both widths and flag increases over 20 percent
