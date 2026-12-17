# TastyAI delivery by Sunday, December 20, 2026

Omar wants a working BEON demo. Start with a Spanish conversation over real RecipeNLG records. Keep all AI spending within $25 including evaluation and demo runs. Start with 50,000 recipes. Keep access private while dataset display rights remain unresolved.

## Landing order

Local work IDs below identify planned PRs. A starts from main. B follows A. C and D can branch independently from B. E follows both. Each change owns its OpenSpec folder and tests. Validate strictly, review the diff, record evidence and merge green PRs under Omar's delegated approval. Respect branch protections.

### A. Profiling baseline
- [x] Check profiling scripts, tests, PROFILING.md and explore-recipenlg against the local CSV. Reconcile 2,231,142 rows and reproduce the sample audit.
- [x] Archive the change and verify the archive. Keep the measured 223.48 seconds as the original full-run reference.

### B. Recipe corpus and search
- [x] In ingestion and search modules, build a reproducible 50,000-record index with IDs, evidence and provenance. Test missing values, duplicate handling and idempotent reloads.
- [x] Run real Italian and low-carb queries. Inspect returned IDs against the CSV. Compare retrieval with a lexical baseline. Reject fabricated matches or lower recall on the frozen evaluation set.

### C. Conversation and tools
- [x] In orchestration, MCP and tracing modules, implement session memory, bounded specialist retries and OpenRouter accounting. Test isolation, references, language and cost limits.
- [x] Trace a live comparison and a refinement. Reject silent relaxation of constraints, unbounded loops or spending beyond the remaining budget.

### D. Browser experience
- [x] In the web client, test recommendation cards, comparisons, selection and unknown values. Drive the Spanish flow in a browser against B, then repeat with C in E.
- [x] Record first render and interaction timings on the same device before and after changes. Investigate repeatable regressions over 20% before merging.

### E. Integrated verification and submission
- [x] Connect image generation, run deterministic and model-judge evaluations, and capture real latency, tokens, cost and orchestration traces. Compare against C and D and rerun regressions.
- [x] Use Poteto verification and formal verification skills once behavior stabilizes. Check the latest-list selection rule, isolation and bounded retries. Document assumptions, counterexamples and proof limits.
- [x] In Spanish request Italian low-carb dinner, compare the first two, refine to under 30 minutes and select the second from the latest list. Check source-backed ingredients, directions and image. If timing is unknown, disclose it and offer an explicit choice. Exercise a supported positive case separately.
- [ ] Check the original BEON rubric if available. Deliver a private review link, separate architecture document, spec history and 5–10 minute demo with 4–5 turns, traces, evaluations and code.

Use deployment secrets for OPENROUTER_API_KEY. Request hosting access only if needed. Ask Omar before any extra expense or public release.

## Local chat checkpoint

Chromium at widths 390 and 1280 selected source 1105854 after comparison, empty time refinement and explicit time reset. Next replace the narrow Spanish parser with structured intent handling and source-grounded translation. Add specialist evaluation, time evidence, semantic retrieval and traces. This loopback prototype must stay private.

## Candidate review checkpoint

The deterministic specialist keeps combined filters across time reset and expands from 3 to 24 hits when needed. Chromium verified three soup titles and both search attempts at 390 and 1280 pixels. The trace covers retrieval only. Next add structured multilingual intents, specialist evaluation beyond title rules and full interaction traces. Keep paid calls disabled until a secure key and budget guard exist.

## Live provider checkpoint

Two Qwen ingredient requests used 148 tokens and $0.0000204 total according to OpenRouter. The Chromium run issued one request for a Spanish salmon and broccoli query, then opened 1684957 locally. The checkbox is opt-in on the first typed message only. Next extend intent handling and language persistence. Keep outputs/ai-budget.db intact, share the budget across future paid operations and keep deployment disabled until access and budget controls are ready.

## Session language checkpoint

English and Spanish chat replies follow first-turn lexical cues. Recipe text remains in English. Ingredient translation requires fresh consent per message. Chromium verified a Spanish selection after English comparison and a paid second-turn refinement followed by local selection. Three total provider calls across runs cost $0.0000306. Next prioritize source-grounded recipe localization and traceable specialist evaluation. Keep unverified times unknown.

## Localization checkpoint

Two paid synthetic Chromium tests preserved numbers and exposed the original. Five recorded calls total cost $0.0000712. Offline Chromium checked rejection against a real selection on both viewport sizes. Next prioritize grounded specialist evaluations and semantic search. Keep actual records local during automated tests.

## Local semantic checkpoint

Built 50,000 local vectors with one zero vector. Chromium verified both languages at both widths. Selecting alternatives to 1105854 then the first match opened 1237551 while preserving both title constraints. No paid requests. Next freeze a relevance evaluation independent of title rules and assess specialist performance. Preserve outputs/semantic.npz with its matching database.

## Evaluation checkpoint

The specialist recovered 9 of 9 reviewed soup slots from a 7 of 9 baseline. These are development examples. The judge failed joint grading and passed isolated controls twice. Bounded retry verification covered 511 sequences and caught a scratch mutation. Chromium passed both widths. The ledger records 15 calls totaling $0.0002871 including calibration failures. Next implement a narrow MCP tool boundary and interaction traces. Broader relevance and model quality remain open.

## MCP checkpoint

The loopback chat now calls search_recipes through the Python MCP SDK. Three filter cases matched direct SQLite results. Chromium verified the open fifth-turn trace and both language flows at both widths. No provider calls. Next consolidate local and provider spans into interaction-level accounting and address replay cost. No deployment yet.

## Interaction trace checkpoint

The chat now exports per-turn metadata with replay spans, local and provider timings, and reported token and cost totals. Chromium verified isolated charges, failed translation and reset. A real synthetic translation reported 125 tokens and $0.0000203. The local ledger records 16 calls totaling $0.0003074. Next prioritize opt-in image generation with verified pricing and a separate conservative reservation sized for image costs. Keep access private.

## Image checkpoint

Integrated opt-in images with selection verification and per-turn charges. AkashML routing failed before generation. Two Black Forest Labs calls succeeded, including live mobile Chromium. Ledger reports $0.0343074 total and $0.46 reserved, counting failed attempts. Next address private deploy readiness, shared budget enforcement and session persistence. No service provisioned.

## Preference memory checkpoint

An explicit local preset carries normalized preferences between sessions. Chromium checked both widths, blocked storage, corrupt data, deletion, cross-profile isolation and replay without provider calls. No deployment or model spending. Next address private deployment packaging, access controls and durable shared budget storage before any release.

## Protected preview checkpoint

Render Blueprint validated against https://render.com/schema/render.yaml.json. A fresh Python 3.12 environment rebuilt 50,000 records and vectors from the existing verified CSV in scratch storage. Local TLS Chromium passed authentication, selection and similarity at both widths. No Render service provisioned. A free web service exposes a public login endpoint and disables paid features. Obtain approval for exposure and confirm usage rights before provisioning. Next prepare the separate BEON architecture document and reproducible demo evidence. Keep the full AI demo local until shared spending controls are available.

## BEON rehearsal checkpoint

See ARCHITECTURE.md and DEMO.md. Both offline and live-image five-turn Chromium runs selected 1105854 and matched SQLite lists. The judge controls returned 111 and 110. The ledger reports $0.0513492 over 22 attempts with $0.58 reserved. Keep the trace and rendered image private. The original rubric, a final recording, positive verified timing comparisons and release approval remain open. Next prioritize a small reviewed timing evidence set with explicit scope, conflicting clues and positive comparisons. Never infer totals by adding steps.

## Timing checkpoint

Reviewed all eight extracted totals and rebuilt the local index and vectors. Chromium at 390 and 1280 px compared 20 and 10 minutes and selected #1892466. The offline rehearsal still selected #1105854 with unknown timing. No new spend. Next prepare a private demo recording covering both outcomes. Keep deployment on hold pending permission and rights review.

## Private walkthrough checkpoint

Recorded and inspected all nine scenes of the 45-second offline MP4 (see DEMO.md). Verified both comparison outcomes, zero spend and rejection of mixed recording and illustration flags. The video stays outside Git. Next audit the demo against the original BEON rubric if available. Keep release on hold.

## Comparison selection checkpoint

Reproduced disabled choices after comparison. Chromium now opens #1892466 by click at both widths. The offline five-turn flow still selects #1105854. No spend. The handoff summarizes the original PDF, which remains unavailable locally. The 45-second clip predates this fix and covers chat only. Next assemble the 5–10 minute private walkthrough outlined in DEMO.md with actual trace, judge and deterministic evidence, architecture and code. Keep release on hold.

## Full private review checkpoint

Rendered and decoded the 330-second 1080p film under outputs/beon-y3emwx01/TastyAI.mp4. Inspected all 22 scenes. The current offline rehearsal and deterministic checks accompany separately labeled historical FLUX and Qwen evidence. No new spend. See DEMO.md for reproduction. The original assignment PDF, distribution rights and explicit release approval remain outstanding. Avoid re-rendering unchanged evidence.

## Selection verification checkpoint

An unavailable ordinal left a prior similarity seed active. Fixed in 0e6b3b1. The original implementation fails the one-result Dinner → first → second → Similar recipes case. All 11,204 bounded histories now pass, including a sequential fresh-session check. See .agents/skills/verify-tastyai-selection/SKILL.md for scope. The separate retry checker covers 511 patterns. No new provider calls. The original exercise PDF remains unavailable. Keep the existing film private. Next investigate the outstanding lexical baseline comparison in B.

## Alternative retrieval checkpoint

Froze title families before scoring. Production semantic mean recall@3 was 32.72% against 24.38% token Jaccard on 27 seeds. Verified the pinned digest and all 89 unique seed and result rows against the CSV. No ranking changes or provider spend. Next check the outstanding browser performance measurements against available prior evidence. Keep deployment private.

## Browser performance checkpoint

Measured the prior chat at 63d3bbc and the current chat at 9d21dd5 on the same host. See DEMO.md for both viewport tables and limitations. The largest median increase was 9.7% on desktop comparison. No 20% review trigger or provider spend. No UI tuning indicated. Keep existing media private. Next reconcile the remaining integration checklist against stored live evidence before deciding whether further work is needed.

## Integrated review checkpoint

The offline and archived live five-turn traces both passed verify_trace. Both replayed 1, 1, 2, 3 and 3 MCP calls for the chat actions. The live image added three validation spans and $0.017 on turn five. Current offline Chromium selected #1105854 and matched the SQLite ingredient and instruction lists. Both widths also selected #1892466 after comparing known totals. Cached illustration success and offline provider failure both passed. The historical Qwen controls and live costs are documented in DEMO.md. No new provider calls.

The local ledger has 22 reservations totaling $0.58. Twenty-one calls report $0.0513492 combined. One ten-cent reservation has no reported charge. Keep it reserved. The private repository and 330-second film are ready for owner review. The original assignment PDF was unavailable. Do not grant external access or publish without permission and source rights clearance. With no new requirements or evidence, avoid repeating paid runs or modifying the verified build.

## Agentic increment

Treat 7ac729e as the prototype. The original BEON PDF requires non-deterministic specialist iteration. The hosted planner now delegates constrained searches to a model reviewer. Automatic final actions and a separate activity dialog run on the protected profile. A live local five-message Chromium rehearsal returned #1105854 with Spanish translation and an illustration. One initial run misread half an hour as a comparison. A regression check now protects that explicit limit. Reproduce the offline hosted flow with verify_agents.py. Keep the original film for comparison. Next expand evaluation of open-ended requests, localized titles and reviewer decisions, then record one new session with its own trace and graph.

## Hosted ready dinners

Verified Spanish suggestions, faster alternatives, inclusive 30-minute refinement, comparison and localized selection with an illustration in Chromium using OpenRouter. Rebuild both indexes when changing timing rules. Timing coverage is partial. Check known boundary cases with test_ready.py.

## Full catalog

Built 2,231,142 private records and 128-dimensional byte vectors. The local build has 26,168 estimates and 126 reported durations. Unknowns remain excluded from minute searches. Chromium with real OpenRouter verified Japanese vegetarian selection under 20 minutes, Spanish details and an image. The Italian flow passed at 390 and 1280 pixels. Keep old pilot evaluation numbers separate.

## Dinner memory

LangGraph now routes retrieval and specialist review. Preferences support arbitrary supported minute bounds. Explicit liked meals are browser-local and can seed related searches. Verify with verify_memory.py and verify_memory_bounds.py. The private demo still uses a shared login, so browser storage avoids shared server-side memory. No infrastructure change.

## Preference consent

Explicit first-person preferences can be saved separately from the current dinner constraints. The browser prompts before replacing the single saved preset. Run test_preferences.py through unittest and verify_memory.py with the full private index. Broad category-only retrieval prioritizes meal titles.
