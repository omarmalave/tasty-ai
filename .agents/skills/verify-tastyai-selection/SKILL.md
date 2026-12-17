---
name: verify-tastyai-selection
description: Check ordinal references after changing chat replay, ranking or similarity selection.
---
Run `python3 -B verify_selection.py` at the repository root with Python 3.12. Synced with chat.py respond at 0e6b3b1. A selected ID must come from the latest list. An invalid choice must clear the similarity seed, or alternatives may refer to the wrong meal.

The checker covers 11,204 histories. Start with Dinner and append zero to four actions drawn from three English ordinals, comparison, similarity, Dinner and an unsupported exclusion. Each search yields a distinct ordered list of the same size (zero through three) without conflicts. Check the final recipe, all seeds and a subsequent fresh first-choice request. This covers sequential replay only. Concurrent sessions, changing sizes, real retrieval, natural language variants and browser storage are outside the bound.

Read failures as turns, list size, expected and actual IDs, then expected and actual seeds. Replay Dinner → first → second → Similar recipes with one candidate. A second lookup using ID 10 means the invalid ordinal retained a stale seed. Confirm prompt recognition and the intended transition before changing the reference model. Use /maintain-formal-verification-skill and move the sync commit only after checking correspondence and rerunning the stale-seed mutation.
