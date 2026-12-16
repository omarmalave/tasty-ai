## Why

Can TastyAI offer two or three Italian, low-carb dinner candidates in under 30 minutes? Separate coverage rates cannot tell us whether the same recipes satisfy each constraint. A step duration can also make a slow recipe look fast.

## What Changes

- Document the exact [RecipeNLG snapshot](https://huggingface.co/datasets/Mahimas/recipenlg), its terms and any unresolved usage questions.
- Profile every row for parsing, completeness, duplication, diversity and text size. Estimate how well ingredients agree with directions and extracted entities.
- Measure explicit time and yield evidence. Audit cuisine and dietary clues for ambiguity and conflicts.
- Count distinct candidates with overlapping evidence for the reference query. Show where candidates drop out and which gaps merit enrichment.
- Measure local processing time, throughput and peak memory to inform batch sizing.

## Capabilities

### New Capabilities

- `dataset-profiling` — Generate a reproducible report from a local snapshot.

### Modified Capabilities

None.

## Impact

The profiler runs offline against an unchanged input. Keep data and run outputs out of Git. Defer cleaning, enrichment, embeddings, production storage, external models and index sizing to later changes.
