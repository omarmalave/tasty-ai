# TastyAI architecture

A recommendation starts with a RecipeNLG record. Models interpret the request, assess candidates and translate text. The application resolves the recipe ID and verifies it again before requesting an illustration.

## How a turn works

```mermaid
flowchart TD
    UI[Browser] -->|Message and active state| O[Python orchestrator]
    O <-->|Intent and action| P[Qwen planner]
    O -->|New search| G[LangGraph retrieval]
    G --> M[MCP search_recipes]
    M --> D[(SQLite FTS5 and recipe data)]
    M --> Q[(Qdrant Cloud)]
    Q -->|Vector scores| M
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

TastyAI gives a component an agent role when it needs to choose the next action based on new evidence. The orchestrator interprets a follow-up such as “something quicker”. The specialist decides whether the results warrant another search. A tool performs a requested operation, while internal functions handle fixed steps such as checking a time limit or translating the chosen recipe.

| Component | Responsibility and rationale |
|---|---|
| [Orchestrator](agents.py) | Combines a Qwen planner with Python control logic. The model interprets the message, prior filters and up to three option titles. Python validates the action, merges constraints and dispatches work. This keeps the transition rules testable. |
| [Search specialist](agents.py) | A separate Qwen role sees the request, attempted searches, titles, ingredient cues and durations. It can accept, stop or change optional terms after inspecting results. A LangGraph loop allows up to three distinct searches. Required terms stay fixed. |
| [MCP server](recipe_tools.py) | Exposes one read-only tool, `search_recipes`. It limits inputs and result counts and keeps arbitrary SQL and paid model calls outside the tool interface. |
| [Candidate checks](chat.py) | Fixed rules reject conflicts and can expand a search from three to 24 candidates. This deterministic expansion is separate from the specialist's decision to revise a query. |
| [Translation](intent.py) and [illustration](dish.py) | Each operation has one input and a bounded output. Neither chooses a next task. Keeping them as functions makes failures and charges attributable to the selected dish. |

“Which is faster?” compares the displayed dishes in place. “Something faster than the second one” starts a new search. For a 15-minute second dish, only recipes under 15 minutes qualify. Without a specific reference the assistant uses the shortest known duration in the list. The search also respects the existing limit and a default ceiling of under 30 minutes. If the reference time is unknown, the assistant explains that it cannot verify the improvement.

A direct Python call would be simpler for a single client. MCP lets another compatible client discover the search tool and its input schema without importing the orchestration code. The web service starts the MCP server as a local subprocess next to the SQLite index. Using standard input and output avoids a separate network endpoint and its authentication requirements. The costs are subprocess startup and message serialization.

## Conversation state and privacy

The [browser tab](chat.html) keeps working memory in JavaScript and sends it with each message. After a search, the orchestrator returns a compact record of the language, filters, time limit and search terms. When the diner asks for “the second one”, the server replays the search to resolve the recipe ID. This saves the server from storing a transcript, but repeats some work and depends on stable ordering. If a saved meal resolves to a different ID, the server stops before translation or illustration.

LangGraph tracks attempts within one search. A persistent checkpoint keyed to the shared login could mix different diners’ conversations. Instead, reloading the tab clears the active conversation. Preferences and meals that the diner explicitly saves survive in `localStorage`.

- **Preferences.** [Explicit first-person statements](preferences.py) can produce a save prompt. A closed vocabulary limits what can be proposed. Saving replaces one preset after confirmation.
- **Meal history.** Up to five positive feedback events retain a title, date, source ID and normalized selection path. A related search uses that meal and its original constraints.
- **Procedures.** The planner and specialist prompts, validation rules and retry limits are versioned in code. A conversation cannot rewrite them.

Saves belong to a browser profile and origin. Shared profiles share memories. To resume a conversation across devices, the server would need to authenticate each diner and check ownership of the conversation before loading its checkpoint.

## Development approach and challenges

We used spec-driven development with [OpenSpec](openspec/specs). For example, when a diner asks for an Italian chicken dinner and then requests fewer carbs, the next search must retain both chicken and Italian cuisine. The [refinement scenario](openspec/specs/conversation/spec.md#scenario-lower-carb-chicken) also requires the reply to stay in English. [Regression tests](test_sessions.py) exercise that behavior with deliberately incorrect planner output. [Browser evaluations](evaluate_sessions.py) check the selected recipe ID against the displayed order and can optionally use a model judge to assess the conversation.

Two issues shaped the data pipeline. Duplicate titles crowded out alternatives, and a duration in a recipe often described just one step. We deduplicate the shortlist and exclude unknown durations from time-limited searches. During translation, a fluent answer could still change a quantity. We check numbers before display and allow one retry to bound the cost of a failed translation.

## Catalog and ranking

[Profiling](PROFILING.md) exposed duplicates, ambiguous quantities and many instructions that mention only one cooking step. A 50,000-row development sample helped test retrieval before the [full build](catalog.py). The build verifies the source digest and schema, parses lists, compresses the original fields and assigns each record a one-based CSV ordinal. Keeping the original fields makes an audit possible.

Initial searches use SQLite FTS5 over titles, ingredients and inferred tags. Broad category requests prioritize meal titles. Hosted search filters incomplete records and removes duplicate titles from the shortlist. Dietary and cuisine cues remain approximate. The system cannot establish allergy safety or exact nutrition.

[Timing rules](timing.py) keep declared totals separate from estimates. A declared total takes precedence. For simple cold dishes, the estimator uses the number of ingredients and steps and the length of the instructions. For a single supported bake or slow-cooker interval, it adds a preparation allowance to the upper end of the stated range. Other cooking or waiting steps can make that estimate unreliable. Unknown durations cannot satisfy a limit. These estimates help plan a meal and cannot establish safe cooking times.

Both catalog builds use the same enrichment function. It recognizes cuisine terms in titles and checks salad ingredients for produce and common sources of starch or added sugar. It skips suspect quantities such as “12 teaspoon”. This conservative screen can also exclude valid bulk recipes. When timing priority applies, reported totals rank ahead of estimates, then unknown durations. The source ordinal identifies records and breaks ties. It carries no dietary or timing information.

The [vector build](catalog.py) fits TF-IDF and truncated SVD on 40,000 seeded examples of titles and ingredients. It projects batches of 2,048 recipes into 128 dimensions. Each normalized coordinate is scaled by 127 and rounded to a signed byte. The browser never needs the projection or database credentials.

With [Qdrant](vector_store.py) configured, the MCP process projects English search terms into the same space. SQLite selects eligible candidates first. Qdrant computes exact dot products for their IDs. The ranker blends the original rank with vector similarity within each priority group. A lower score cannot make a time violation eligible. Terms outside the vocabulary contribute no vector signal. This approach can reorder matches but cannot recover a dish excluded by the lexical query.

**More like this** uses the selected recipe as the query. For up to 4,096 eligible IDs the app combines vector scores with title overlap. Broader filtered requests use a local scan to bound the request size. Unfiltered requests ask Qdrant for the nearest neighbors. The selected ID is excluded.

The remote collection stores numeric IDs and vectors on disk as float16, which represents every signed byte exactly. Exact scoring avoids a second graph index at the cost of scanning for unrestricted neighbors. The local copy supports replay during outages. The MCP process compares sample vectors before using the collection and falls back to local scoring on a mismatch, timeout or incomplete candidate set. Activity identifies the scoring backend for each search.

## Models, costs and failure handling

OpenRouter routes planning, review, Spanish translation and evaluation to `qwen/qwen3-30b-a3b-instruct-2507`. The planner supports English and Spanish. A request in another language may receive a reply in either supported language. Common words in the opening message anchor the language. The planner resolves ambiguous openings, and the search preset carries the language across turns. Spanish recipes are translated before display. The server checks line counts and numeric expressions, retries altered quantities once and blocks invalid output. These checks cannot guarantee equivalent meaning.

`black-forest-labs/flux.2-klein-4b` receives a prompt built from culinary tags. The interface renders the recipe while the image loads. A failed image request leaves the instructions available.

A local SQLite ledger reserves one cent per text request and ten cents per illustration attempt under a $25 cap. Failed requests retain reservations. Provider-reported costs can differ from reservations. Separate instances and ephemeral files cannot enforce a shared lifetime cap.

We built [Activity](chat.html) into the chat so a diner can inspect a turn without sending a copy of the trace to another service. Traces live in the tab and disappear on reload unless exported. Investigating patterns across sessions would require collecting those exports or adding a central trace store.

Each trace records request durations, model decisions, retrieval counts, tokens and reported costs. Elapsed request time already includes nested server and model calls. The JSON export excludes messages, recipe contents, credentials and image bytes. See [verification commands](DELIVERY.md#verify-changes) for regression checks and judge calibration.
