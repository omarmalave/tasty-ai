## Why

We need evidence about data quality and processing cost before selecting recipes for retrieval. A missing serving count or a time mentioned in one step can mislead comparisons.

## What Changes

- Profile RecipeNLG offline and report coverage, duplication, diversity and text length.
- Measure how often explicit times and yields can be recovered.
- Produce evidence for a separate cleaning and indexing decision.

## Capabilities

### New Capabilities

- `dataset-profiling` — Generate a reproducible report from a local snapshot.

### Modified Capabilities

None.

## Impact

Local analysis only. No production database, embeddings, external model calls or changes to the source.
