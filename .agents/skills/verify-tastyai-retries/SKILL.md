---
name: verify-tastyai-retries
description: Run the bounded exhaustive check after changing specialist filters, retries or ordering.
---
Run `python3 -B verify_retries.py` from the root using Python 3.12. It enumerates every conflict bit sequence of length 0 through 8 (511 total) against chat.py review_candidates and eligible_dish, synced at 9512be6. A stable prefix backend must receive identical filters at depth 3 and optionally 24. Only the first three nonconflicting records may appear in order. A violation can recommend a flagged record or silently lose preferences.

Read a failure as conflict flags, expected IDs, actual records and calls. Replay that prefix before changing the contract. A scratch depth change from 24 to 4 failed on two eligible rows followed by one conflict. No guarantee covers longer lists, database behavior, soup predicates, language or model quality. Review the implementation and assumptions with maintain-formal-verification-skill before advancing the sync commit.
