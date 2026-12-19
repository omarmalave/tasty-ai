# evaluation Specification

## Purpose

Check retrieval, conversation outcomes and cost attribution independently of model grading.

## Requirements

### Requirement: Search evidence
The evaluation suite SHALL compare rankers on the same fixed recipe families and check source provenance.

#### Scenario: Changed source
- **WHEN** a result differs from the pinned source record
- **THEN** the audit rejects it

### Requirement: Session checks
Deterministic checks SHALL compare language, constraints, ordering and the final recipe ID. Optional model judgments SHALL be reported separately.

#### Scenario: Wrong second dish
- **WHEN** a fluent answer opens a different recipe from the selected card
- **THEN** the deterministic check fails regardless of the judge score

#### Scenario: Invented comparison
- **WHEN** a judge accepts a synthetic answer that invents a fastest option without times
- **THEN** the judge control fails

### Requirement: Session evidence
A recorded session SHALL show the actual interaction and its timing, usage and decisions. Regression results from separate runs SHALL remain distinguishable from session metrics.

#### Scenario: Missing evidence
- **WHEN** a five-turn rehearsal has an incomplete trace or an unaccounted provider charge
- **THEN** the rehearsal check fails

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [alternative-recall](../../changes/archive/2026-12-18-alternative-recall/) · `python3 -B evaluate_alternatives.py` compares recall at three and audits recipe sources against the pinned CSV.
- [evaluate-specialist](../../changes/archive/2026-12-18-evaluate-specialist/) · `python3 -B -m unittest test_evaluate test_sessions` checks false positives, comparison evidence and selected IDs. See [live checks](../../../DELIVERY.md#verify-changes) for paid grading.
- [verify-chat-session](../../changes/archive/2026-12-18-verify-chat-session/) · `python3 -B -m unittest test_trace` checks missing turns and unexpected charges in synthetic traces.
- [private-demo](../../changes/archive/2026-12-18-private-demo/) used the 50,000-row pilot. For the current offline conversation run `bash .agents/skills/verify-tastyai/run.sh` and check both comparison outcomes.
- [record-walkthrough](../../changes/archive/2026-12-18-record-walkthrough/) · `ffprobe -v error -show_entries format=duration recording.mp4` reports the duration in seconds. Substitute the finished recording path, check for 300–600 seconds and compare playback with the exported trace.
- [chat-latency](../../changes/archive/2026-12-18-chat-latency/) · `python3 -B measure_chat.py` compares the offline chat with its pinned revision in a checkout with Git history. Inspect median paint and turn times at both widths.
