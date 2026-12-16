## 1. Establish provenance

- [x] 1.1 Verify source availability, schema, revision, size and digest. Document terms and unresolved uses with dated references.
- [x] 1.2 Record the offline command, parser settings, rule definitions, sample design and seed. Keep raw data and outputs out of Git.

## 2. Verify on fixtures

- [x] 2.1 Test two identical valid records separated by one malformed record at batch sizes 1 and 2. Expect three inputs, one failure and one redundant valid row. Check stable samples and reconciliation.
- [x] 2.2 Verify step-only, component, conflicting and explicit totals, item yields, servings and the strict 30-minute boundary.
- [x] 2.3 Test title claims, ingredient hints, conflicts, missing evidence, duplicate exclusion, the 1-of-3 intersection and an empty denominator.
- [x] 2.4 Implement the batch profiler. Verify field distributions, character lengths, unavailable tokens without a tokenizer and incomplete-run handling. Record the test command and results.

## 3. Profile the snapshot

- [x] 3.1 Reconcile the full scan and report nulls, blanks, parse errors, exact duplicates, source, ingredient, step and length distributions and diversity.
- [x] 3.2 Estimate near duplication and ingredient agreement with directions and NER. Document sampling limits and review examples of matches and misses.
- [x] 3.3 Report time, yield, cuisine, diet and dinner evidence. Show individual and cumulative counts, denominators and rates. Audit conflicts and missed clues.
- [x] 3.4 Record wall time, throughput, peak memory and run conditions. Verify equivalent work and repeatability before comparing configurations.
- [x] 3.5 Review aggregate findings, uncertainty and enrichment options with Omar before choosing cleaning rules, tokenizer or index size.
