# TastyAI architecture

A recommendation starts with a RecipeNLG record. Models interpret the request, assess candidates and translate text. The application resolves the recipe ID and verifies it again before requesting an illustration.

## How a turn works

```mermaid
flowchart TD
    UI[Browser] -->|Message and active state| O[Python orchestrator]
    O <-->|Intent and action| P[Qwen planner]
    O -->|New search| G[LangGraph retrieval]
    G --> M[MCP search_recipes]
    M --> D[(SQLite FTS5 and local vectors)]
    D -->|Matches| M
    M -->|Candidates| G
    G -->|Evidence| S[Qwen search specialist]
    S -->|Revise optional terms| G
    S -->|Accept or stop| O
    O -->|Compare or select| R[Resolve latest list]
    R --> L[Localize response]
    O -->|Suggestions| L
    L --> UI
    UI -->|Selected ID| I[Verify ID and request FLUX image]
    I --> UI
```

The diagram shows the possible routes. **Activity** builds an execution graph for each turn. Each model event records how many searches have finished so the graph can place retries and history lookups in order. Exported actions include the same ordered steps. A comparison can reuse the last list without starting another round of specialist review.

## Who makes each decision?

| Component | Responsibility and rationale |
|---|---|
| [Orchestrator](agents.py) | Combines a Qwen planner with Python control logic. The model interprets the message, prior filters and up to three option titles. Python validates the action, merges constraints and dispatches work. This keeps the transition rules testable. |
| [Search specialist](agents.py) | A separate Qwen role sees the request, attempted searches, titles, ingredient cues and durations. It can accept, stop or change optional terms after inspecting results. A LangGraph loop allows up to three distinct searches. Required terms stay fixed. |
| [MCP server](recipe_tools.py) | A local subprocess exposes one read-only tool, `search_recipes`, over stdio. It bounds inputs and result counts. Clients share the same retrieval contract without arbitrary SQL, a network listener or access to paid operations. The trade-off is process startup and serialization. |
| [Candidate checks](chat.py) | Fixed rules reject conflicts and can expand a search from three to 24 candidates. This deterministic expansion is separate from the specialist's decision to revise a query. |
| [Translation](intent.py) and [illustration](dish.py) | Each operation has one input and a bounded output. Neither chooses a next task. Keeping them as functions makes failures and charges attributable to the selected dish. |

For example, “something quicker” normally starts a search under 30 minutes. With an active time limit and known durations, the assistant can identify the quickest current option. This heuristic does not guarantee a dish faster than every previous suggestion.

## Conversation state and privacy

The browser holds up to 20 turns in a tab. The orchestrator returns a compact search state with language, filters, a time bound and normalized terms. It replays actions against the index to resolve “the second one” or “more like this”. Replay avoids a shared server transcript and repeats some local work. It depends on stable ordering. A saved selection that resolves to a different ID fails before localization or illustration.

LangGraph holds state for one discovery request. The shared service login cannot distinguish individual diners, so the application keeps persistent memory in the browser rather than a shared server checkpoint.

- **Preferences.** [Explicit first-person statements](preferences.py) can produce a save prompt. A closed vocabulary limits what can be proposed. Saving replaces one preset after confirmation.
- **Meal history.** Up to five positive feedback events retain a title, date, source ID and normalized selection path. A related search uses that meal and its original constraints.
- **Procedures.** The planner and specialist prompts, validation rules and retry limits are versioned in code. A conversation cannot rewrite them.

Saves belong to a browser profile and origin. Shared profiles share memories. Cross-device synchronization would require a separate identity and storage design.

## Catalog and ranking

[Profiling](PROFILING.md) exposed duplicates, ambiguous quantities and many instructions that mention only one cooking step. A 50,000-row development sample helped test retrieval before the [full build](catalog.py). The build verifies the source digest and schema, parses lists, compresses the original fields and assigns each record a one-based CSV ordinal. Keeping the original fields makes an audit possible.

Initial searches use SQLite FTS5 over titles, ingredients and inferred tags. Broad category requests prioritize meal titles. Hosted search filters incomplete records and removes duplicate titles from the shortlist. Dietary and cuisine cues remain approximate. The system cannot establish allergy safety or exact nutrition.

[Timing rules](timing.py) keep declared totals separate from estimates. A declared total takes precedence. The system estimates selected dishes and simple assembly recipes. It avoids summing individual steps because some overlap and others omit waiting time. Unknown durations cannot satisfy a limit.

**More like this** uses the selected record as the query. The full build fits TF-IDF and truncated SVD on 40,000 seeded examples. It projects 2,048 records per batch into 128 dimensions and stores normalized vectors as signed bytes. Ranking scans blocks of 8,192 vectors. Filtered searches combine positive vector similarity with title overlap. Quantization can change close rankings. Local vectors avoid a second database service at the cost of scanning the index for each related search.

## Models, costs and failure handling

OpenRouter routes planning, review, Spanish translation and evaluation to `qwen/qwen3-30b-a3b-instruct-2507`. The intended conversation languages are English and Spanish. Common words in the opening message anchor the language. The planner resolves ambiguous openings, and the search preset carries the language across turns. Spanish recipes are translated before display. The server checks line counts and numeric expressions, retries altered quantities once and blocks invalid output. These checks cannot guarantee equivalent meaning.

`black-forest-labs/flux.2-klein-4b` receives a prompt built from culinary tags. The interface renders the recipe while the image loads. A failed image request leaves the instructions available.

A local SQLite ledger reserves one cent per text request and ten cents per illustration attempt under a $25 cap. Failed requests retain reservations. Provider-reported costs can differ from reservations. Separate instances and ephemeral files cannot enforce a shared lifetime cap.

[Browser traces](chat.html) record request durations, model decisions, retrieval counts, tokens and reported costs. Elapsed request time already includes nested server and model calls. Export excludes messages, recipe contents, credentials and image bytes. See [verification commands](DELIVERY.md#verify-changes) for regression checks and judge calibration.
