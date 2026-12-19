# agentic-search Specification

## Purpose

Separate model decisions about relevance from deterministic checks on candidate eligibility.

## Requirements

### Requirement: Evidence-guided search
The orchestrator SHALL validate the planner action and delegate search review to a specialist. The specialist can accept, stop or revise optional terms after seeing candidate evidence. Each LangGraph run SHALL use at most three distinct queries and retain required terms and filters.

#### Scenario: Optional term has no matches
- **WHEN** an Italian chicken request with an optional style yields no results
- **THEN** a retry can remove the style while retaining chicken and Italian cuisine

#### Scenario: Repeated query
- **WHEN** the next proposed search duplicates a prior attempt
- **THEN** the graph stops before issuing the duplicate

#### Scenario: Planner unavailable
- **WHEN** the model fails during planning
- **THEN** the orchestrator reports degraded operation and attempts local replay

### Requirement: Candidate screening
For each query the deterministic reviewer SHALL preserve order and reject flagged conflicts. It may expand from three to 24 candidates once to fill the list.

#### Scenario: Misleading soup match
- **WHEN** a soup search returns a dip and two eligible soups in the first three positions
- **THEN** the reviewer excludes the dip and checks the deeper results with the same filters

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [agentic-search](../../changes/archive/2026-12-18-agentic-search/) · `python3 -B -m unittest test_agents` checks required terms, retry bounds and planner failure.
- [review-candidates](../../changes/archive/2026-12-18-review-candidates/) · `python3 -B verify_retries.py` checks eligibility, result order and search depths for conflict sequences up to length eight.
