# TastyAI architecture

TastyAI recommends records from one pinned RecipeNLG snapshot. The central constraint is provenance. Search may return no matches, a comparison may be inconclusive, and a generated image may be approximate. A model cannot create an alternative source recipe.

This document describes the local application exercised on December 17, 2026. The [demo guide](DEMO.md) links observable behavior to the implementation. The hosted design follows the BEON Final Exercise, pages 2–5. The recorded walkthrough covers the earlier prototype at 7ac729e or before.

## One interaction

```mermaid
flowchart TD
  UI[Browser] -->|Normalized turns| O[Python orchestrator]
  O -->|Message, filters, option titles| Q[Qwen planner via OpenRouter]
  Q -->|Bounded action| O
  S -->|Titles and total times| R[Qwen search specialist]
  R -->|Change optional focus, accept or stop| S
  R --> L

  O -->|Search constraints| S[Candidate reviewer]
  S -->|search_recipes| M[MCP stdio server]
  M --> D[(Read-only SQLite FTS5)]
  M --> V[Optional local semantic vectors]
  D --> S
  V --> S
  S -->|Insufficient eligible hits, one retry| S
  S -->|Up to three records| O
  O -->|Cards, comparison or selection| UI
  UI -->|Selected ID and normalized turns| G[Server rechecks selection]
  G -->|Selected source for Spanish translation| Q
  G -->|Culinary tags| F[FLUX via OpenRouter]
  F --> UI
  Q -->|Checked translation| UI
  Q -.-> L[(Local spending ledger)]
  F -.-> L
```

- **Orchestrator.** [agents.py](agents.py) delegates interpretation to a structured Qwen planner. It supplies the current user message, prior preset and up to three option titles. Python owns constraint merging, language, replay and dispatch. The client retains canonical history. Selection, comparison and media validation can replay it through [chat.py](chat.py) without repeating paid planning. The local prototype uses the deterministic parser.
- **Specialist.** A second Qwen role reviews actual retrieved titles and durations against the request and previously attempted searches. It chooses acceptance, rejection or a revised optional focus. The host preserves mandatory terms and structured filters, prevents duplicate searches and allows at most three model reviews. The deterministic 3-to-24 candidate expansion remains a retrieval helper. Separating model decisions from filter enforcement allows query exploration without granting general database access. The reviewer sees limited evidence and cannot certify dietary safety.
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

### Hosted dinner timing and localization

The index stores estimates separately from declared totals. Source totals win. See [timing.py](timing.py) for reviewed snapshot IDs and conservative assembly estimates. Unknown totals cannot satisfy a time filter. A faster request uses a sub-30-minute search, without guaranteeing a shorter duration than every previous option. Inclusive 30-minute requests use an exclusive integer bound of 31. Ingredient-based dietary matches are qualitative, without measured macros.

The hosted Spanish response waits for translated titles or the complete selected recipe. If numeric validation fails, the server retries affected lines once with quantities masked and checks the restored values. Failed validation blocks display. This protects numeric expressions but cannot prove semantic equivalence.

### Full deployment index

The hosted build supersedes the development sample. [catalog.py](catalog.py) streams all pinned rows into SQLite. A contentless FTS5 table indexes titles, ingredients and inferred categories. Compressed source fields are decoded for shortlisted rows. Timing evidence is separate and indexed. The vegetarian filter combines plant ingredients, animal-product exclusions and checks of shortlisted directions. Cuisine tags are title cues or regional dish names. These heuristics have incomplete coverage.

The full semantic model fits 40,000 seeded documents. It projects 2,048 rows at a time to 128 normalized coordinates and stores signed bytes in source order. Similarity search scans blocks of 8,192 vectors, retains a score per document and ranks positive matches within active filters. Filtered alternatives combine latent similarity with title overlap to favor the same type of dish. Quantization can change near ties. The development NPZ format remains available for sample builds.

### ADR: Explicit memory on a shared demo login

The browser owns working memory (current search and replay actions). A LangGraph StateGraph in agents.py owns per-request discovery state. Retrieval returns candidates and review decides whether to retry. Only optional focus changes on a retry. The graph has no shared checkpointer. Reconstructing from bounded actions avoids storing visitor conversations under the same demo username.

Semantic memory is one explicitly saved search profile. Episodic memory stores up to five positive feedback events, each with a title, timestamp, one-based source ID and canonical replay path. Recall validates that replay still selects that ID before localization, illustration or a related search. The server rejects a mismatch with HTTP 409. Similarity uses the selected recipe vector and the episode's original constraints. A new search never silently inherits a previous visitor's data.

Procedural memory is static and versioned with code. PLAN and REVIEW in agents.py encode role instructions. The host enforces the retry budget, eligibility and numeric translation checks. The model cannot write rules. Activity labels working, semantic and episodic use without exporting saved values.

The isolation boundary is browser profile and origin. A new device cannot retrieve saves. Authenticated per-user storage would be needed for cross-device sync. A larger web instance alone would not provide identities or durable storage.

### Preference proposals

[preferences.py](preferences.py) is a stateless recognizer over the current message only. A small grammar and a closed vocabulary map explicit first-person clauses to validated catalog filters. This keeps temporary requests, model guesses and prior turns out of the proposed memory. The tradeoff is lower recall on unfamiliar wording. The browser shows the proposal, checks for concurrent changes and writes a single local preset only on confirmation. A replacement discards previous filters. Proposals are omitted from trace exports. Broad category-only searches try named main dishes first, retaining the original query as a fallback.
