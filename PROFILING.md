# RecipeNLG offline profile

Omar approved the expanded exploration scope on 2026-12-16. The question is whether the same distinct recipes carry enough evidence for the Italian, low-carb, under-30-minute query. No recipe labels are published by this scan.

## Provenance and usage

Reviewed 2026-12-16. The [hosting API](https://huggingface.co/api/datasets/Mahimas/recipenlg) identified revision `38412addeaba309879c96f3129c47cb2f3d53791`. The [file listing](https://huggingface.co/datasets/Mahimas/recipenlg/tree/38412addeaba309879c96f3129c47cb2f3d53791) gives 2,294,981,083 bytes and the SHA-256 pinned in profile_recipes.py. The [authors' README](https://github.com/Glorf/recipenlg) reports 2,231,142 records from multiple sources. The host metadata and README give no explicit dataset license. The [project download page](https://recipenlg.cs.put.poznan.pl/dataset) timed out.

Permission for local analysis, demo display and redistribution remains unresolved for each use. Confirm applicable terms with the publisher before relying on permission. Keep records and local reports private. A code license would not establish rights to recipe content.

## Reproduce

Linux, Python 3.12, standard library only. Run from the repository root. Obtain the CSV separately if absent. The profiler checks the pinned digest before parsing.

```sh
mkdir -p data outputs
curl -fL https://huggingface.co/datasets/Mahimas/recipenlg/resolve/38412addeaba309879c96f3129c47cb2f3d53791/RecipeNLG.csv -o data/RecipeNLG.csv
python3 -B -m unittest -v
python3 -B profile_recipes.py --batch 1024
python3 -B audit_sample.py > outputs/audit.json
```

The local profile contains a sample of raw text. The sample audit runs separately. Use only a complete profile. Wall time includes hashing, parsing, SQLite grouping and the first report write. It excludes acquisition, final timing metadata and the sample audit. Peak RSS comes from Linux getrusage in KiB. Throughput counts every logical input record. One run describes this machine only.

## Counting rules

- Read UTF-8 with Python's strict Excel CSV dialect, default field size limit and an exact seven-column header including an unnamed index. Decode ingredients, directions and NER as JSON lists of strings. Blank and JSON null lists count as missing and empty. Field counters may overlap. Invalid lists and wrong widths count once per malformed record. A CSV framing failure aborts the scan.
- Count length in characters across title and space-joined ingredients and directions. Histograms include all valid records. Group by SHA-256 of the exact JSON tuple of title, ingredients and directions using temporary SQLite storage. Keep the first occurrence for coverage. Require nonblank title, ingredient text and direction text. All coverage fractions use this denominator.
- Look for Italian, low-carb and dinner wording in titles. Flag sugar, flour, rice or pasta in ingredient text as potential conflicts with a low-carb claim. Italian seasoning, cauliflower rice and zucchini noodles are hints only. The conflict rule may flag substitutes and small quantities. Joint coverage requires both title cues, no flagged conflict and a labeled total below 30 minutes.
- In directions, count integer minute/hour expressions after total or total time. Unresolved total time labels and conflicting values count as ambiguous. Count prep, cook and rest labels independently. Other duration mentions are step cues. Count serves/servings and selected item yields separately. These are lexical coverage probes. They miss alternative wording, may capture a component total and cannot establish actual elapsed time or nutrition.
- Use reservoir sampling with seed 42 over eligible records, up to 2,000. Count distinct trimmed case-folded NER strings (lowercase). For each ingredient line with ASCII words, check for any lowercase word shared with instructions and separately with NER. Units and common words inflate overlap. Compare all unordered sample pairs by Jaccard similarity of ASCII word sets across titles, ingredients and directions, flagging scores at least 0.90. This exploratory pair frequency has low sensitivity to rare clusters. It cannot estimate the fraction of rows to delete.

## Findings on 2026-12-16

The checksum matched. All 2,231,142 logical rows parsed and satisfied the completeness check. There were zero exact repeats under the specified key, zero blank fields or null lists and 573 empty NER lists. Gathered contributed 1,643,098 rows and Recipes1M supplied 588,044. Token percentiles are unavailable pending tokenizer selection.

| Metric | p10 | median | p90 | p99 |
|---|---:|---:|---:|---:|
| Ingredient lines | 4 | 8 | 14 | 22 |
| Steps | 2 | 5 | 13 | 27 |
| Characters | 279 | 579 | 1,391 | 2,680 |

Coverage below uses all 2,231,142 eligible rows. Rates are rounded. Component and yield indicators can overlap.

| Evidence | Count | Percent |
|---|---:|---:|
| Italian title | 16,049 | 0.71932 |
| Low-carb title | 1,882 | 0.08435 |
| Low-carb title with conflict | 796 | 0.03568 |
| Italian seasoning clue | 14,512 | 0.65043 |
| Diet substitute clue | 79 | 0.00354 |
| Dinner title | 6,200 | 0.27788 |
| Italian then low-carb after conflict screen | 12 | 0.00054 |
| Both after screen then total below 30 minutes | 0 | 0.00000 |
| Total below 30 minutes alone | 102 | 0.00457 |
| Recognized total | 368 | 0.01649 |
| Ambiguous total | 343 | 0.01537 |
| Absent or unrecognized total | 2,230,431 | 99.96813 |
| Prep | 1,992 | 0.08928 |
| Cook | 57,508 | 2.57751 |
| Rest | 5,818 | 0.26076 |
| Other duration | 1,597,866 | 71.61651 |
| Servings | 105,406 | 4.72431 |
| Item yield | 4,559 | 0.20433 |
| Unknown yield | 2,121,221 | 95.07333 |

The sample contained 2,572 distinct NER strings. Of 17,320 ingredient lines with words, 13,283 shared a word with directions and 16,862 with NER. No pair among 1,999,000 sampled pairs reached 0.90 similarity. Check within similar titles before deciding on deduplication.

### Review and decisions

- Ordinal 628642 illustrates a direction miss because it refers collectively to ingredients. Ordinal 39373 triggered the sugar conflict on a sugar-free product. Review negation and substitutes before using exclusions.
- Ordinal 44400 has an explicit total. Ordinal 40141 has a component total followed by hours of chilling. Even the 368 hits require context review. Of the 12 combined candidates inspected, 1173274 has an eight-hour step while 1134989 gives grilling time per side. Neither supplies a reliable fast total. Italian sausage can also trigger a cuisine cue.
- Prioritize a labeled evaluation set covering time scope, negation and cuisine before enrichment. Test whether long mandatory steps can rule out fast results while leaving other totals unknown. Keep the index size open.

### Verification

Twelve tests passed. The first 50,000 CSV records gave identical content and sample IDs for batches of 128 and 1,024. A full scan with batch 1,024 took 223.48 seconds at 9,984 rows/s and peaked at 128,364 KiB RSS on Linux, Python 3.12.14, Xeon Platinum 8573C, two CPU quota, 8 GiB RAM, uncontrolled cache after hashing. No configuration comparison.

The first full run retained two extra reservoir entries. The fix bounds replacements to slots 0 through 1,999. Replaying the seeded draws independently reproduced the first 2,000 IDs exactly. A second CSV pass verified every selected record and all 12 combined candidates. The audit uses the corrected sample. Full run timing predates the fix. A forced boundary test covers the original defect.
