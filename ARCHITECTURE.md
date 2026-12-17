# TastyAI architecture

TastyAI recommends records from one pinned RecipeNLG snapshot. The central constraint is provenance. Search may return no matches, a comparison may be inconclusive, and a generated image may be approximate. A model cannot create an alternative source recipe.

This document describes the local application exercised on December 17, 2026. The [demo guide](DEMO.md) links observable behavior to the implementation. The original assignment PDF was unavailable in the workspace. The requirements below follow the project handoff.

## One interaction

```mermaid
flowchart TD
  UI[Browser] -->|Normalized turns| O[Python orchestrator]
  UI -->|Recognized ingredient list| Q[Qwen via OpenRouter]
  Q -->|English terms| UI
  O -->|Search constraints| S[Candidate reviewer]
  S -->|search_recipes| M[MCP stdio server]
  M --> D[(Read-only SQLite FTS5)]
  M --> V[Optional local semantic vectors]
  D --> S
  V --> S
  S -->|Insufficient eligible hits, one retry| S
  S -->|Up to three records| O
  O -->|Cards, comparison or selection| UI
  UI -->|Optional selected ID and turns| G[Server rechecks selection]
  G -->|Selected text with consent| Q
  G -->|Culinary tags| F[FLUX via OpenRouter]
  F --> UI
  Q -->|Checked translation| UI
  Q -.-> L[(Local spending ledger)]
  F -.-> L
```

- **Orchestrator.** [chat.py](chat.py) reconstructs preferences, language and the latest list from at most 20 user turns. A selection refers to that list. An empty result invalidates earlier positions. Only an explicit reset removes the time bound. The bilingual parser recognizes a limited vocabulary. Ambiguous opening messages default to Spanish.
- **Specialist.** The reviewer decides whether three hits suffice. It rejects flagged conflicts and checks soup context. If the first page is full but has fewer than three eligible results, it expands from 3 to 24 once. It never relaxes filters. This is deterministic autonomous iteration with a fixed policy. There is no independent LLM planning agent or general semantic verifier.
- **Tool.** [recipe_tools.py](recipe_tools.py) exposes only search_recipes over a long-lived local MCP session. It bounds arguments and result count. SQLite opens read-only. Keeping search behind this interface lets a separate MCP client reuse it without exposing arbitrary SQL or paid actions. The CLI calls the same search function directly for parity checks. Stdio adds process startup and serialization overhead but requires no network service.
- **Functions.** Text normalization, evidence checks, vector ranking and trace formatting have fixed inputs and outputs. They need no model or independent loop. The UI requests optional model work through the Python server. It never receives API keys.

## Data and retrieval decisions

The [profile](PROFILING.md) found 368 candidate totals across 2,231,142 rows, including component times. The index accepts only specific metadata layouts with a single explicit total. Manual review covered all eight matches in the pinned 50,000 rows. Three report less than 30 minutes. These are source claims. The app never sums steps because parallel work and resting time can distort the result. Unknowns fail duration filters and prevent a comparison winner.

[recipes.py](recipes.py) retains all 1,882 low-carb title cues and fills to 50,000 with seeded sampling. One-based CSV ordinals identify records within this revision. The loader parses lists, removes exact repeats in sample selection and retains unmodified source fields. Title cues and coarse conflict flags are qualitative evidence. They cannot establish nutrition, allergy safety or cuisine authenticity. The resulting corpus intentionally overrepresents rare queries.

| Decision | Rationale and cost |
|---|---|
| SQLite FTS5 for initial retrieval | Local exact terms and structured filters are reproducible. English wording and aliases limit recall. |
| Latent semantic analysis for alternatives | [semantic.py](semantic.py) fits TF-IDF and 128-dimensional truncated SVD on 12,000 seeded records and projects batches of 1,024. Cosine ordering preserves explicit SQL constraints. One zero vector is excluded. This is dish-to-dish similarity only. |
| Defer hosted PostgreSQL, pgvector and neural encoders | The current subset fits local storage. A hosted vector service adds provisioning and evaluation work. Compare against a frozen relevance set before changing retrieval. |
| Python HTTP server and browser JavaScript | A single local process owns the MCP child. Synchronous execution simplifies the demo but a slow provider blocks other requests. Production concurrency and account isolation remain open. |

## Memory and privacy

[chat.html](chat.html) keeps active turns in tab memory. The server replays searches on every interaction. This avoids server session storage but repeats local work and assumes a stable index. Paid ingredient calls become normalized terms before replay. They are never automatically repeated. A selected ID must still match before a translation or illustration.

An explicit save writes one browser-local preset containing language, title filters, time limit and up to six normalized keywords. Reuse starts a fresh search. Forget removes the preset. Other users of the same browser profile can see it. There is no cross-device history. The only persistent server-side interaction data is the local spending ledger. Operators can separately save redacted traces.

## Paid operations and observability

| Action | Provider input and output controls |
|---|---|
| Ingredient translation | Qwen3 30B Instruct 2507 receives only the recognized ingredient list after prefix removal. Validate up to six English words. |
| Spanish recipe translation | The same model receives the selected title, ingredients and directions on a zero-retention route. Check numeric expressions and line counts. Preserve the original. These checks cannot guarantee semantic equivalence. |
| Illustration | FLUX.2 Klein 4B receives a fixed template with allowlisted culinary tags. Verify route pricing and accept an inline raster response. Label it as generated. |
| Evaluation | Qwen judges synthetic comparison responses independently. Calibration includes a deliberately invented time. |

[OpenRouter](https://openrouter.ai/api/v1/models) provides model access and reported usage. [intent.py](intent.py) reserves one cent for each text call and ten cents for each image attempt before transmission. SQLite serializes reservations under a $25 local cap. Failures retain reservations. Reported spend and reserved capacity differ. Protect the ledger across restarts. Multiple independent copies cannot enforce a shared budget.

Browser traces record request durations, specialist depths, hits, accepted counts, replay flags, model IDs, tokens and USD. Request time includes server and provider work. Adding nested measurements would double-count latency. Unknown provider charges remain marked unknown. Export omits messages, recipe contents, credentials and image bytes.

## Verification and release boundaries

[OpenSpec](openspec/changes) records proposals, designs, scenarios and tasks. Profiling is archived. Active changes still require reconciliation with the final implementation. The [verification map](.agents/skills/verify-tastyai/features/README.md) covers browser journeys. [verify_retries.py](verify_retries.py) checks all 511 conflict sequences through length eight for a stable prefix backend. A scratch mutation changing the retry depth from 24 to 4 failed. The check does not prove relevance or model quality.

The Render service requires a password and same-origin submissions. Setting OPENROUTER_API_KEY enables optional paid actions. Before each production call the app checks cumulative key usage at /api/v1/key and rejects reservations above $24, leaving $1 against the project cap. The same key must remain in use across restarts. Provider reporting delays, concurrent deployments and key rotation prevent a hard distributed guarantee. The SQLite ledger on free Render storage is ephemeral. Keep secrets and traces outside Git.
