# Development and deployment

## Build the catalog

Use Python 3.12 with SQLite FTS5. Allow several gigabytes of temporary space for the 2.29 GB source CSV and the derived indexes. Check the [source terms](PROFILING.md#provenance-and-usage) before downloading or displaying recipe data.

```sh
python3 -m venv outputs/venv
. outputs/venv/bin/activate
python3 -m pip install -r requirements.txt -r requirements-semantic.txt
OPENBLAS_NUM_THREADS=1 python3 -B build_preview.py
```

The build verifies the pinned snapshot and writes the indexes under `outputs/`. To reuse a local copy at `data/RecipeNLG.csv`, replace the last command with this one.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B -c 'from build_preview import prepare, recipes; prepare(recipes.SOURCE)'
```

Run `python3 -B chat.py` and open [localhost](http://127.0.0.1:8077/). This local interface uses the deterministic parser, source times and English source recipes. The hosted interface enables the planner, specialist, time estimates, automatic localization and illustration when configured with OpenRouter.

For a smaller development index, run `python3 -B recipes.py --build` with the source CSV in place, then `OPENBLAS_NUM_THREADS=1 python3 -B semantic.py`. This replaces the active indexes with a 50,000-record sample. Rebuild the full catalog before running full-index checks.

## Configure Qdrant Cloud

The full build writes `outputs/catalog.i8` and the query projection in `outputs/catalog.npz`. SQLite and the local vectors work without a remote service. For hybrid ranking, create a dedicated cluster and separate database keys for indexing and read-only queries.

1. Keep a private JSON file outside the repository with `QDRANT_URL` (the HTTPS cluster endpoint including port 6333) and `QDRANT_INDEX_KEY` (manage/write). Restrict access to the file owner.
2. Run `python3 -B index_vectors.py --config ~/.tastyai-qdrant` from the full build. The importer derives the collection name from the packed vector digest. Repeating the command skips complete batches and upserts missing points by source ID. Wait for the exact count of 2,231,142.
3. Set only `QDRANT_URL`, `QDRANT_COLLECTION` (the printed name) and `QDRANT_API_KEY` (read-only) in the service environment. Keep the indexing key off the web service.
4. With the read settings available locally, run `python3 -B verify_qdrant.py` and `CHECK_QDRANT=1 python3 -B verify_agents.py`. The first compares online ranking with an outage replay and reports literal title coverage on 30 queries. Title coverage alone cannot establish semantic relevance. The second checks both browser widths and the exported traces.

To disable hybrid ranking, remove the collection setting and restart the service. Existing selections depend on ranking order. Start a fresh chat after changing the ranking configuration.

## Verify changes

Each [current specification](openspec/specs) links to the changes it covers and lists the checks that exercise it. The verification notes reflect the current code. Archived proposals and task lists describe individual iterations, including earlier deployment policies and the development sample.

| Command | Coverage |
|---|---|
| `python3 -B -m unittest` | Search, state, model contracts, access controls and error handling |
| `python3 -B evaluate.py` | Three retrieval queries with expected source IDs for each index |
| `python3 -B evaluate_alternatives.py` | Lexical and semantic recall on fixed recipe families, with source audit. Requires the CSV. |
| `python3 -B verify_selection.py` | Ordinal selection over bounded conversation histories |
| `python3 -B verify_retries.py` | Candidate ordering and conflict handling |
| `python3 -B verify_memory_bounds.py` | Time corrections and isolation between conversations |
| `npx --yes @fission-ai/openspec@2.4.1 validate --all --strict` | Change specifications. Requires Node.js. |

For browser checks install Python Playwright and provide Chromium at `/usr/bin/chromium`. Run the following from the project root with the full index. The hosted-path checks use synthetic provider responses and the real local MCP server.

```sh
bash .agents/skills/verify-tastyai/run.sh
python3 -B verify_agents.py
python3 -B verify_memory.py
python3 -B verify_preview.py
```

The last check also needs OpenSSL. The [browser test map](.agents/skills/verify-tastyai/features/README.md) describes the expected behavior.

**Paid evaluation.** With `OPENROUTER_API_KEY` in the environment, run `python3 -B evaluate.py --judge`. The judge independently scores an answer that acknowledges missing times and a control that invents a winner. The three digits represent Spanish language, comparison relevance and respect for missing evidence. A mismatch fails the run. This isolates the missing-time case.

Run `python3 -B evaluate_sessions.py --live --judge` for two paid Chromium conversations with the full local index and hosted features enabled. The English desktop session adds a dietary constraint. The Spanish mobile session asks for faster options and sets a 30-minute limit. Both compare two dishes, select the second, request an image and export the execution graph. The script checks language, filters, ordering and source identity. The judge scores language, comparison accuracy and selection using synthetic dialogue and recipe titles. Omit `--judge` to skip grading. The conversations still incur model and image charges.

## Deploy on Render

[render.yaml](render.yaml) defines the Python service, build and health check. Render supplies the hostname and port and generates `PREVIEW_PASSWORD`. Sign in over HTTPS with username `demo` and that password. The service accepts same-origin requests. Only `/health` is anonymous.

Set `OPENROUTER_API_KEY` as a server secret to enable model calls. Automatic code deployments are off. Deploy the intended commit manually and check a conversation after the service becomes healthy. Keep credentials, indexes, recordings and traces out of Git. Local files can disappear on restart or redeploy. Enforce spending limits at the provider as well.
