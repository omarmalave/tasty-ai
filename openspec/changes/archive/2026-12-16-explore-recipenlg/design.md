## Context

RecipeNLG stores ingredients, directions and named entities (NER) as serialized lists. Its CSV lacks dedicated cuisine, nutrition, time and serving columns. A textual clue can support further review while leaving a user constraint unresolved.

## Goals / Non-Goals

Estimate how much of the reference query can be supported from source evidence and what a full scan costs. Leave recipe selection, classification and application architecture open.

## Decisions

### Establish provenance before processing

Record source URL, availability, revision, file size, SHA-256, schema and parser settings. Compare the hosting metadata with upstream terms. Cite sources and access dates for local analysis, demo display and redistribution separately. Flag unresolved uses for review before relying on them. Keep acquisition separate from offline analysis.

### Reconcile the scan

Use logical CSV record ordinals for stable IDs. Count each row once as valid or malformed, even when several lists fail. Track missing, empty and invalid fields separately. Stop and report incomplete input if record boundaries cannot be recovered.

Group valid rows by identical parsed title, ordered ingredients and ordered directions, excluding IDs and provenance. Use disk-backed grouping across batches. Retain the earliest ordinal for counting purposes only. Report distributions on all valid rows and clearly label the distinct subset.

### Measure evidence on the same recipes

Freeze and record the rules before scanning. Separate explicit total, prep, cooking, resting and individual step times. Never add steps to infer elapsed time. Keep ambiguous totals separate from absent totals. Distinguish serving counts from item yields.

Count explicit title claims separately from ingredient hints. For example, Italian seasoning alone cannot establish cuisine. Flag conflicting evidence for review. Missing high-carb ingredients cannot establish low-carb suitability. Avoid inferred nutrition values.

Start with distinct valid recipes having a nonblank title, ingredients and directions with at least one nonblank entry each. Report individual counts and the cumulative intersection for explicit Italian and low-carb title claims without flagged conflicts, then an explicit unambiguous total below 30 minutes. Use the same starting denominator throughout. Report dinner wording separately because meal context may be implicit. These counts measure evidence availability only.

### Check uncertainty and cost

Use a seeded sample of stable IDs independent of batch order. Report sample design, size, seed, denominators and limitations. Document near-duplicate similarity rules and candidate pool. Compare ingredient mentions with directions and NER separately. Review matches, conflicts and misses with examples to expose alias errors and missed cues.

Report character lengths and, when configured, tokenizer name, version, input fields and token percentiles. Measure wall time from opening input through writing the report, rows per second and peak resident memory. Record hardware, runtime, batch size, cache conditions and measurement method. Compare batch sizes only on equivalent completed work. Report repetitions, spread and observed bottlenecks before recommending a faster configuration.

## Risks / Trade-offs

Title claims miss unlabeled recipes and may be wrong. Exact grouping can miss formatting variants. A sparse intersection warrants checking missed evidence before proposing enrichment or shrinking the corpus.

## Open Questions

- Which uses are supported by the source terms?
- Which evidence gaps justify enrichment, and which should remain unknown?
- Which tokenizer, quality thresholds and index size preserve enough diversity?
