## Context

The full dataset may exceed memory. Source fields can contain malformed lists or ambiguous instructions.

## Goals / Non-Goals

Measure quality across the full snapshot. Defer record removal, enrichment and index sizing.

## Decisions

Scan batches with stable source identifiers. Record the input digest, parser settings, sampling seed and any tokenizer version. Aggregate exact counts across batches. Label sampled near-duplicate and agreement estimates with sample size and method.

Separate explicit total time from step durations. Report unknowns and ambiguous cases independently. Review a sample of matches and misses before recommending extraction rules.

## Risks / Trade-offs

Ingredient aliases can inflate disagreement. Publish examples alongside rates. Character counts remain useful until a tokenizer is selected.

## Open Questions

Which tokenizer should represent the embedding candidate? Which quality thresholds preserve enough diversity?
