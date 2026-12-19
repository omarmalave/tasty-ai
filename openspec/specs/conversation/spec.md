# conversation Specification

## Purpose

Let diners refine and compare results without losing their language or the identities of the dishes.

## Requirements

### Requirement: Language and constraints
The assistant SHALL keep the opening language, English or Spanish, and carry forward required terms, cuisine, diet and time constraints across follow-ups.

#### Scenario: Lower carb chicken
- **WHEN** an English Italian chicken dinner request is followed by a request for fewer carbs
- **THEN** the next search retains chicken and Italian cuisine, adds the low-carb filter and answers in English

#### Scenario: Mixed languages
- **WHEN** an English conversation continues with a Spanish comparison
- **THEN** the comparison remains in English

#### Scenario: Empty timed search
- **WHEN** no eligible dinner has a usable duration within the limit
- **THEN** the assistant offers a time reset without silently dropping other constraints

### Requirement: Comparison and selection
A time comparison SHALL preserve the latest list and name a winner only if both compared durations are known and unequal. Selecting by position SHALL resolve against the displayed order.

#### Scenario: Equal times
- **WHEN** both dishes take ten minutes
- **THEN** the comparison reports a tie

#### Scenario: Incomplete timing
- **WHEN** only one dish has a duration
- **THEN** the assistant can report that time without naming a winner

#### Scenario: Selection after comparison
- **WHEN** the diner chooses the second option after comparing the first two
- **THEN** the selected source ID matches the second card

### Requirement: Stale selection
An invalid ordinal SHALL clear the active selection while leaving the latest list available for a correction.

#### Scenario: Missing third option
- **WHEN** a diner chooses the only dish, then requests the third option and asks for alternatives
- **THEN** the assistant asks for a selection without issuing a similarity query

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [local-chat](../../changes/archive/2026-12-18-local-chat/) · `python3 -B -m unittest test_chat` checks selection, empty searches and time resets.
- [session-language](../../changes/archive/2026-12-18-session-language/) · `python3 -B -m unittest test_chat test_sessions` checks mixed-language follow-ups, ingredient replay and bilingual sessions.
- [comparison-selection](../../changes/archive/2026-12-18-comparison-selection/) · `python3 -B -m unittest test_times test_sessions` checks that comparison retains the order used for selection.
- [selection-reset](../../changes/archive/2026-12-18-selection-reset/) · `python3 -B verify_selection.py` checks ordinal changes and subsequent search calls over bounded histories.
