# retrieval Specification

## Purpose

Rank eligible records by lexical and vector evidence while keeping recipe text in SQLite.

## Requirements

### Requirement: Hybrid ranking
Configured hybrid search SHALL score a filtered shortlist with Qdrant and preserve eligibility and priority groups. Terms outside the projection vocabulary SHALL contribute no vector score.

#### Scenario: Strong but ineligible match
- **WHEN** a dish would score well but violates the requested time limit
- **THEN** the dish cannot appear in the results

#### Scenario: Remote outage
- **WHEN** the collection is unavailable or returns incomplete candidate scores
- **THEN** the tool can compute scores from local vectors

#### Scenario: No collection configured
- **WHEN** the operator omits the Qdrant settings
- **THEN** the initial search uses local catalog ranking

### Requirement: Similar dishes
An alternatives request SHALL use the selected recipe as its seed, preserve the search constraints and exclude the seed from the new choices.

#### Scenario: New list
- **WHEN** a diner chooses the first similar dish
- **THEN** the ordinal resolves against the new list

#### Scenario: No seed
- **WHEN** a diner requests alternatives before choosing a recipe
- **THEN** the assistant asks for a selection without querying neighbors

### Requirement: Catalog import
The importer SHALL use stable point IDs and a separate write credential. The web service SHALL use only query access.

#### Scenario: Resumed import
- **WHEN** the importer processes an uploaded batch again
- **THEN** the number of points does not increase

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [similar-recipes](../../changes/archive/2026-12-18-similar-recipes/) · `python3 -B -m unittest test_similar` checks the seed, required filters and selection updates.
- [qdrant-retrieval](../../changes/archive/2026-12-18-qdrant-retrieval/) · `python3 -B -m unittest test_vectors` checks resumable imports, signed scoring and fallback. For an indexed cluster, [compare remote and local replay](../../../DELIVERY.md#configure-qdrant-cloud).
