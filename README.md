# TastyAI

TastyAI is a bilingual recipe chat. The hosted build indexes all 2,231,142 RecipeNLG records. The development sample contains 50,000 records. Refine a search across turns, compare reported total times, select a recipe and explore similar dishes. The low-carb filter uses title cues. The app cannot verify nutritional suitability or compare nutrient amounts.

## Hosted agent workflow

With the server key enabled, Render uses [agents.py](agents.py) for free-text interpretation and search review. The current message, normalized search constraints and limited recipe evidence go to OpenRouter. Selecting a dish automatically requests an illustration and, for Spanish sessions, a translation of the source. Use only with authorized data. Inspect **Actividad** or **Activity** for the decision sequence, MCP spans, tokens, cost and export. Hosted Spanish suggestions and selected recipes are localized before the response. A failed check blocks display of the draft. Approximate total times include preparation and are labeled separately from source totals.

Run `python3 -B verify_agents.py` to exercise this path with real MCP and synthetic provider responses. The default local chat and earlier video retain the prototype controls described below. The recorded video predates the hosted agent workflow.

## Private BEON review

- Read the [architecture](ARCHITECTURE.md) for orchestration, MCP, retrieval and spending controls.
- Follow the [five-turn demo](DEMO.md#five-messages) and inspect [recorded metrics and evaluation results](DEMO.md#evidence-from-december-17-2026).
- The [5:30 review film](DEMO.md#full-private-review) is stored privately outside Git. The guide explains how to assemble it from local evidence.
- Inspect the [OpenSpec history](openspec/changes), [profiling results](PROFILING.md) and [delivery checklist](DELIVERY.md).

The local chat works without an API key. Optional OpenRouter features share a $25 project budget. Keep the source dataset, generated media, credentials and traces private.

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

The development index keeps low-carb title matches and fills the remaining slots by seeded sampling. Search uses English terms in titles and ingredients. IDs are one-based CSV record positions. Treat matches as candidates. A review flag indicates an ingredient conflict. Time limits exclude unknown totals, so the final query currently returns no rows. The local index stays in outputs/.

For indexes built before source timing support, rerun the build above and then `OPENBLAS_NUM_THREADS=1 python3 -B semantic.py`. Run `python3 -B recipes.py --under 30` without dietary filters to see three reported totals below the limit.

## Local chat

Install the chat dependencies with `python3 -m pip install -r requirements.txt`. After indexing, run `python3 -B chat.py` and visit http://127.0.0.1:8077/. The local English and Spanish prototype supports suggested queries, comparison, a 30-minute limit and ordinal selection. It displays English source recipes. It cannot certify nutrition, allergens or cooking times. Keep this development server on loopback.

Run `python3 -B verify_chat.py` in a second terminal with Python Playwright and system Chromium to check both viewport sizes against the pinned index.

### Automatic ingredient translation

Set OPENROUTER_API_KEY in the server environment or private .env file. The browser recognizes common Spanish ingredient lists such as “tengo salmón y brócoli” and automatically sends only the ingredient phrase for translation. Recognition uses a limited vocabulary. Buttons, saved searches, prior turns and dietary restrictions stay local during lookup. Model usage appears in the expandable trace. This cannot guarantee dietary or allergy safety.

With the local server running, use `LIVE_INTENT=1 python3 -B verify_chat.py` to include one paid request. Leave the flag unset for offline checks. The model is [Qwen3 30B Instruct](https://openrouter.ai/qwen/qwen3-30b-a3b-instruct-2507). Checked [pricing and structured output availability](https://openrouter.ai/api/v1/models) on 2026-12-17. The local ledger in outputs/ai-budget.db reserves one cent per text attempt and ten cents per image attempt including failures. Preserve it across runs. This guard covers this workspace only. Do not replicate it across deployments without shared accounting and an upstream spending cap.

### Spanish recipe translation

In the offline prototype only, after selection the Spanish interface offers a separate paid translation button. Use it only for recipes you have permission to send. It shares the selected title, ingredients and steps with OpenRouter on a zero-data-retention route. Original text stays accessible. The server checks the selected ID, line count and numeric expressions. Review units and meaning against the original. The checks cannot establish translation accuracy.

Run `python3 -B verify_translation.py` with the local index and a configured key for one paid Chromium smoke test. It substitutes a synthetic recipe before invoking the provider. The ordinary browser suite simulates rejection without sending any recipes.

### Similar recipes

After building the lexical index, install the optional dependencies with `python3 -m pip install -r requirements-semantic.txt`. Run `OPENBLAS_NUM_THREADS=1 python3 -B semantic.py` from the repository root. Rebuild after any change to recipes.db. Select a dish and choose **Similar recipes** or **Recetas similares**. With the chat running, use `CHECK_VECTORS=1 python3 -B verify_chat.py` to verify selection in both languages.

The development model fits [TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) and [latent semantic analysis](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.TruncatedSVD.html) on 12,000 seeded records. It projects batches of 1,024 titles and extracted ingredient names into 128 dimensions. [NumPy](https://pypi.org/project/numpy/2.3.5/) computes cosine scores over normalized vectors. The optional pins reproduce the tested Python 3.12 environment with [scikit-learn 1.8.0](https://pypi.org/project/scikit-learn/1.8.0/). Search excludes the seed and nonpositive scores. Existing SQL constraints and specialist checks still apply. This feature finds related dishes. Free-text search remains lexical.

### Regression checks

- `python3 -B evaluate.py` checks three fixed soup queries against source IDs reviewed from ingredients and preparation. Each missing or unexpected result loses a slot. This development set cannot measure general relevance.
- `python3 -B evaluate.py --judge` adds two paid synthetic checks. The judge grades Spanish, comparison and uncertainty separately. Inspect the labels, token counts, latency and USD on standard output.
- `python3 -B verify_retries.py` exhaustively checks short conflict sequences. See the project skill verify-tastyai-retries for bounds.
- `bash .agents/skills/verify-tastyai/run.sh` exercises the browser journeys with local vectors. Keep the verification maps current with maintain-verification-skill and maintain-formal-verification-skill.

### Recipe tools and traces

The chat initializes one MCP stdio session and checks the read-only manifest before serving. To connect a separate local MCP client, launch `python3 -B recipe_tools.py` from this directory. Only `search_recipes` is exposed. It supports English terms, title filters, a time bound, a similar source ID and a limit of 1–24. It opens SQLite in read-only mode. No SQL, filesystem paths or provider credentials appear in the tool interface. The CLI remains an independent reference.

Expand **Turn trace** for each submitted message. Ingredient lookup and optional recipe translation belong to that turn. Elapsed time sums browser requests excluding user think time. Server, MCP and OpenRouter times are nested measurements. Replay recomputes local searches without repeating provider calls. Failed provider actions with missing usage are marked unknown. The ledger remains authoritative for reservations.

Choose **Export traces** before reloading to download session JSON. The export contains timings, model IDs, token counts, reported USD, statuses and retrieval counts. It omits messages and recipe content. Reload clears browser traces.

Python 3.12 uses the tested [MCP 1.29.0 SDK](https://github.com/modelcontextprotocol/python-sdk/tree/v1.29.0) and [AnyIO 4.14.2 blocking portal](https://github.com/agronholm/anyio/blob/4.14.2/docs/threads.rst). The SDK can emit a Pydantic settings warning for the unused lifespan field. Check initialization, discovery and real query parity with `python3 -B -m unittest test_recipe_tools`.

### Optional dish image

Select a recipe and click **Generate image**. The server verifies the source ID and constructs a prompt from a fixed vocabulary of dish and ingredient tags. No source lines, IDs, links or conversation are sent. The route does not promise zero retention. Sparse vocabulary, price changes and provider failures can leave the recipe without an image. Generated illustrations can differ from the food.

The [FLUX.2 Klein 4B endpoint](https://openrouter.ai/api/v1/models/black-forest-labs/flux.2-klein-4b/endpoints) advertised $0.00000341796875 per image output token on 2026-12-17. The app checks the Black Forest Labs route and requests a single square 1K image with no provider fallback. Each of two successful probes cost $0.017. Ten cents is a conservative local reservation, not a provider-enforced price ceiling.

Run `python3 -B verify_image.py --live` for a paid Chromium check using synthetic chicken soup. Repeat with `python3 -B verify_image.py` for a cached offline check. Keep the preview and response in ignored outputs/. The trace export contains only metadata.

### Optional search memory

After a search, choose **Save in this browser** to replace one local preset. Start a new chat and choose **Use preferences** to run a fresh local search. **Forget** removes the saved preset without changing the active conversation.

The key `tastyai.preferences.v1` contains the session language, Italian and low-carb flags, time limit and up to six normalized keywords. Larger searches cannot be saved. Messages, recipes, traces, selection numbers and consent for paid actions are excluded. Anyone sharing this browser profile and origin can see the preset. Reload clears the current chat. Blocking storage disables saving while search continues.

### Protected preview profile

The [Render Blueprint](render.yaml) describes the free service configuration. A [web service](https://render.com/docs/web-services) has a public hostname even with authentication. Obtain approval for that exposure and confirm display rights before provisioning. A [private service](https://render.com/docs/private-services) is reachable only over Render's private network.

The template requests a free Python web service with automatic code deploys off. It generates PREVIEW_PASSWORD. The review username is demo. Use only behind Render TLS and keep credentials in the dashboard. The server accepts the assigned RENDER_EXTERNAL_HOSTNAME and same-origin chat submissions. Close the private browsing session to clear cached HTTP credentials. The anonymous /health response contains no application data.

The build downloads the pinned 2.29 GB CSV to temporary storage, verifies SHA-256 and constructs local SQLite and semantic indexes. Check build resources and free usage allowances before applying. The derived artifacts contain recipe data. Do not publish them. Set OPENROUTER_API_KEY only in the Render environment to enable optional ingredient translation, recipe translation and illustrations. Remove it to disable these routes. Never add a Render API token to the service.

Run `python3 -B -m unittest test_preview` and `python3 -B verify_preview.py` after indexing. The second command needs OpenSSL, Playwright and Chromium. It maps a test hostname to a loopback TLS server with an ephemeral certificate and password. This verifies application behavior only.

### Similar recipe benchmark

After building the index and semantic vectors, run `OPENBLAS_NUM_THREADS=1 python3 -B evaluate_alternatives.py`. Each member of a frozen title family becomes a seed. The relevant set consists of the remaining family IDs. Both methods exclude the seed and conflicts and retain the same Italian or low-carb title flag. The lexical score is token-set Jaccard over the title and ingredient entities, breaking ties by ID. The semantic path uses the production reviewer and vector ranking.

| Title family | Seeds | Lexical recall@3 | Semantic recall@3 |
|---|---:|---:|---:|
| Italian wedding soup | 4 | 58.33% | 58.33% |
| Creamy Italian dressing | 5 | 45.00% | 60.00% |
| Low-carb chicken enchiladas | 3 | 33.33% | 33.33% |
| Low-carb pancakes | 15 | 6.67% | 16.67% |
| Mean across seeds | 27 | 24.38% | 32.72% |

The command checks the snapshot digest and all six stored source fields for each seed and returned ID. It fails on invalid lists, mismatched records or lower overall semantic recall. Pancakes account for 15 of 27 seeds and have a maximum recall of 3/14. These development labels measure title-family recovery. They do not establish dietary suitability, general relevance or superiority over full-text search for free-form prompts.

### Reproduce the full private catalog

Install both requirements files. Run `OPENBLAS_NUM_THREADS=1 python3 -B build_preview.py` to download the pinned source and replace local indexes, or use an existing verified CSV with `OPENBLAS_NUM_THREADS=1 python3 -B -c 'from build_preview import prepare, recipes; prepare(recipes.SOURCE)'`. Keep several GB free during the build. Run `python3 -B -m unittest test_catalog` after indexing.

Try “Busco una cena japonesa vegetariana en menos de 20 minutos”, then select the first option. Minute limits exclude unknown durations. Vegetarian and cuisine filters use text evidence and may misclassify ingredients. They cannot verify allergies. The historical sample evaluations below the development setup describe the smaller index.

### Saved meals in the hosted chat

Select a meal and click **I liked this · Save locally**. Start a new chat and expand **Meals I liked on this browser**. Choose the title to recreate the dish or **More like this** for related suggestions under its original filters. Reopening can trigger fresh translation and illustration calls. No automatic request runs on page load.

The separate key `tastyai.likes.v1` holds the five most recent liked titles, dates, source IDs and normalized replay actions including filters. Each **Forget** deletes one entry. Clearing a preference does not delete a meal or vice versa. Everyone using the same browser profile can access saves. Clear site data to erase both. No cross-device synchronization.

Run `python3 -B verify_memory.py` against the full local catalog and vectors for two-width Chromium verification with synthetic provider responses. Run `python3 -B verify_memory_bounds.py` for bounded time-correction checks.

### Preference suggestions

Try “Soy vegetariana y hoy quiero una cena japonesa en menos de 20 minutos”. The hosted chat uses all three constraints for dinner and offers to remember only the vegetarian preference. Choose **Guardar** to save, **Ahora no** to dismiss, or simply keep chatting. If a saved search already exists, the prompt shows what **Reemplazar** will overwrite. Reuse or forget the preference in the same browser. Liked meals are independent.

The bilingual recognizer covers explicit statements about vegetarian and low-carb diets, supported cuisines and selected foods (chicken, salmon, broccoli, tofu, pasta, quinoa, avocado and spinach). It deliberately skips ambiguous statements, exclusions and allergies. Manual filter saving remains available on ordinary searches.
