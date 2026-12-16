# TastyAI

A conversational web app for discovering recipes from RecipeNLG. Users can refine recommendations across turns and compare earlier options by preparation time or qualitative nutrition. Unknown values should remain explicit.

## Project constraints

An orchestrator owns conversational state and delegates to specialists. At least one specialist must independently evaluate its results and iterate. Document where MCP adds value. Trace interactions and track latency, tokens and cost against the OpenRouter budget. Use repeatable regression evaluations.

## Planned changes

1. **explore-recipenlg** — profile the full dataset offline before choosing quality thresholds or an index size.
2. **prepare-recipe-corpus** — preserve raw records, clean deterministically and enrich selected records in batches. Evaluate local embeddings on a subset.
3. **retrieve-recipes** — benchmark search and filtering against representative queries.
4. **recommend-recipes** — connect retrieval, conversational memory and agents with traces and regression cases.
5. **chat-ui** — verify follow-up questions and comparisons in a browser.

Profiling is complete. See [offline profiling](PROFILING.md) for reproduction steps and source terms. The AI budget is $25. Keep the final architecture document separate from the change history.

## Development

Run `npx --yes @fission-ai/openspec@2.4.1 validate --all --strict` from the repository root. See the [delivery plan](DELIVERY.md).

## Search locally

Use Python 3.12 with SQLite FTS5 and the [verified snapshot](PROFILING.md). Run from the project root.

```sh
python3 -B -m unittest
python3 -B recipes.py --build --italian --low-carb
python3 -B recipes.py chicken --italian
python3 -B recipes.py --italian --low-carb --under 30
```

The index keeps low-carb title matches and fills the remaining slots by seeded sampling. Search uses English terms in titles and ingredients. IDs are one-based CSV record positions. Treat matches as candidates. A review flag indicates an ingredient conflict. Time limits exclude unknown totals, so the final query currently returns no rows. The local index stays in outputs/.
