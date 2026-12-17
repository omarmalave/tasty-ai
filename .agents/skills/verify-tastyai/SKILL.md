---
name: verify-tastyai
description: Exercise TastyAI in Chromium after chat, retrieval or recipe changes.
---
Use Python 3.12 with system Chromium and Playwright. Install requirements.txt. From the repository root follow PROFILING.md for the pinned CSV when missing, then run `python3 -B recipes.py --build` if outputs/recipes.db is missing. Follow README.md to install the optional semantic dependencies and run `python3 -B semantic.py` if vectors are absent or stale. Read features/README.md. Run `bash .agents/skills/verify-tastyai/run.sh`. It checks source IDs first, runs Chromium on a private ephemeral port, stops its own server and leaves evidence in outputs/browser-check.log. Require exit zero and both widths. No paid options. Diagnose missing data before changing expected IDs.
