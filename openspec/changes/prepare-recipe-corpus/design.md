## Decisions

Keep all low-carb title hits and fill to 50,000 from a seeded random sample across the verified snapshot. This favors query coverage over prevalence estimation. Store one-based CSV ordinals and original recipe fields. Index title and ingredients via built-in FTS5. Preserve conflicts as review flags. Leave elapsed time unknown until validated. Replace the local database only after a successful build.

## Risks

Title wording can mislead. Keep search results as candidates for later specialist review.

## Verification

The index passed SQLite integrity checking with 50,000 rows including 1,882 low-carb titles. All 15 dual-title records matched the source title, ingredients and steps. Three carried conflict flags. At depth 15, the literal query "Italian low carb" retrieved 11 of the 15 dual-title records. Structured filtering retrieved all 15 by construction. This checks title coverage only. Independent relevance evaluation remains open. No verified totals qualified under 30 minutes.
