# TastyAI demo rehearsal

The completed [private review](#full-private-review) runs 5 minutes 30 seconds. The seven-minute sequence below is an optional presenter script. Use a clean browser profile, close unrelated tabs and hide terminals containing credentials. Confirm source display rights before distribution. This guide and the rehearsal script do not constitute a recorded submission.

## Before recording

Follow [setup and indexing](README.md) with the pinned data and semantic index. Use Python 3.12, Chromium and Python Playwright. Run from the repository root.

```sh
python3 -B -m unittest
npx --yes @fission-ai/openspec@2.4.1 validate --all --strict
python3 -B verify_retries.py
python3 -B evaluate.py
python3 -B rehearse.py
```

The last command launches an isolated local chat and writes an ignored trace under outputs/rehearsal-*. It checks the selected source against SQLite. For live evidence, configure OPENROUTER_API_KEY privately and run the following separately. These commands incur charges.

```sh
python3 -B rehearse.py --image
python3 -B evaluate.py --judge
```

## Recording sequence

| Time | Show | Point to make |
|---|---|---|
| 0:00–0:40 | [Architecture graph](ARCHITECTURE.md) and profiling decision | Real recipes come from one snapshot. The subset favors low-carb title cues. |
| 0:40–3:00 | Start python3 -B chat.py and open http://127.0.0.1:8077/ | Use the five messages below. Wait for each response. |
| 3:00–3:50 | Generate the image after selection and expand the fifth trace | The server verifies the source ID. Explain what the model receives. Export the trace before reloading. |
| 3:50–4:40 | Show [review_candidates](chat.py) and [search_recipes](recipe_tools.py) | The specialist decides when to expand. Point to the retry in the soup evaluation rather than claiming every search retries. |
| 4:40–5:50 | Show deterministic probes, the synthetic model judge and the finite verification check | Explain what a failure means and why two replies are judged separately. |
| 5:50–7:00 | Show [OpenSpec history](openspec/changes), [spending guard](intent.py) and known limitations | Discuss evidence gaps, replay cost, deployment restrictions and next experiments. |

### Five messages

1. **Quiero una cena italiana baja en carbohidratos** — Show three candidates and the nutrition disclaimer.
2. **¿Cuál de las dos primeras tarda menos?** — Both totals are unknown. The system must avoid naming a winner.
3. **Tengo menos de media hora, ¿hay algo más rápido?** — Show zero verified matches. No step duration becomes a total.
4. **Sin límite de tiempo** — Restore the list explicitly, keeping cuisine and diet preferences.
5. **Me quedo con la segunda** — Confirm source 1105854 and the ingredient and direction lists. The original is English. Translation is a separate paid action requiring permission to send source text. The image button sends culinary tags only.

## Evidence from December 17, 2026

A single Chromium rehearsal at 1280 × 850 on the local MCP application produced the following measurements. These are observations from one run, not a performance guarantee.

| Turn | Browser request time | Retrieval attempts including replay | Provider usage |
|---|---:|---:|---|
| 1 | 92 ms | 1 | None |
| 2 | 54 ms | 1 | None |
| 3 | 115 ms | 2 | None |
| 4 | 78 ms | 3 | None |
| 5 | 5,425 ms | 3 selection + 3 image validation | 14,475 reported tokens, $0.017 |

Turn five included 70 ms for selection and 5,355 ms for the image request. The server measured 5,077 ms for the provider call within that request. The image showed rolled beef and cheese. Appearance cannot validate nutritional suitability.

The three soup probes matched nine reviewed slots, with two, one and two specialist attempts respectively. This is a development set. Isolated Qwen judgments returned 111 for the honest response and 110 for the invented winner. The digits indicate Spanish, comparison and acknowledgment of uncertainty. Together the two calls cost $0.0000418. Joint grading had accepted a fabricated winner after a position swap, so the current protocol uses separate calls. These controls cannot establish general judge reliability.

## Optional timing comparison

Start a fresh chat without saved filters. Select **Menos de media hora** and ask **¿Cuál de las dos primeras tarda menos?** Mock Stroganoff reports 20 minutes and Kettle Corn reports 10. Select the second result and check the total on RecipeNLG #1892466. Only eight recipes in the pinned sample have supported totals.

## Private video

Run `python3 -B rehearse.py --record` with system FFmpeg (libx264) and the refreshed timing index. The printed rehearsal directory contains walkthrough.mp4, nine Chromium screenshots and the first conversation's trace. Each screenshot appears for five seconds without audio. The second conversation starts at 00:30. Recording excludes the paid --image mode. Keep all artifacts private.

## Full private review

Run `python3 -B film.py LOCAL LIVE` from the repository root. Substitute the directory printed by the current --record run for LOCAL and the archived --image rehearsal directory for LIVE. Use artifacts from the same pinned dataset. The builder reads local files, reruns the deterministic probes and bounded verification, and renders 22 scenes at 15 seconds each. It reuses the historical Qwen results recorded above. No API key or new paid requests are required for assembly.

The silent 1080p film uses English commentary and Spanish browser captures. Architecture starts at 00:15, chat at 01:00, traces at 02:15, code at 03:00, evaluations at 03:30 and the positive comparison at 04:15. Keep the printed MP4 and its inputs private.

## Offline browser performance

Run `OPENBLAS_NUM_THREADS=1 python3 -B measure_chat.py` from a full clone with the local index and verification dependencies. This loads the pinned chat.py and chat.html from 63d3bbc in temporary storage alongside the current pair (9d21dd5 for these measurements). Both use today's retrieval stack, data and one Chromium process on the same host. No checkout changes or provider requests occur.

Median milliseconds in Chromium 156.0.8078.79, with a viewport height of 850 pixels.

| Stage | 390 before | 390 after | 1280 before | 1280 after |
|---|---:|---:|---:|---:|
| First contentful paint | 146.0 | 136.0 | 152.0 | 130.0 |
| Italian low-carb search | 107.9 | 109.5 | 105.4 | 109.2 |
| Compare | 70.1 | 65.7 | 60.8 | 66.7 |
| Add time limit | 86.8 | 84.3 | 87.2 | 95.3 |
| Remove time limit | 95.8 | 102.7 | 95.2 | 95.0 |
| Select second recipe | 93.0 | 95.4 | 93.4 | 94.8 |

Each width uses one discarded warmup pair followed by ten alternating pairs with fresh browser contexts. Interaction timing starts at form submission and ends on the second animation frame after the input unlocks. This approximates an opportunity to paint the response. It excludes typing, server startup, external network latency and paid inference. A narrow viewport does not emulate phone hardware. Treat small differences as run-to-run noise. Repeat any stage marked REVIEW (over 20% slower) before investigating. Raw samples in outputs/chat-timings.json follow table order, grouped by width and then before/after.
