# memory Specification

## Purpose

Keep active context in the tab and let diners choose what the same browser can recall later.

## Requirements

### Requirement: Preference consent
The hosted chat SHALL propose only supported preferences from affirmative personal statements. It SHALL require confirmation before saving or replacing a preset.

#### Scenario: One dinner and a lasting preference
- **WHEN** the diner says “Soy vegetariana y hoy quiero una cena japonesa en menos de 20 minutos”
- **THEN** the proposed preference contains only vegetarian while the current search keeps the other constraints

#### Scenario: Temporary request
- **WHEN** the diner requests a vegetarian dinner for a guest
- **THEN** no personal preference is proposed

#### Scenario: Dismissed suggestion
- **WHEN** the diner ignores or dismisses a proposal
- **THEN** the existing saved preference is unchanged

### Requirement: Recall and deletion
The browser SHALL retain one saved preset and at most five liked meals per origin and profile. Diners can erase preferences and meals independently.

#### Scenario: New chat
- **WHEN** a diner reuses a saved vegetarian search under 20 minutes
- **THEN** the new search preserves the original limit

#### Scenario: Forgotten preset
- **WHEN** the diner deletes the preset and reloads
- **THEN** the browser no longer offers that preset

#### Scenario: Corrupt preset
- **WHEN** an invalid saved search is loaded
- **THEN** the app refuses it without sending provider requests

#### Scenario: Stale meal
- **WHEN** replaying a liked dish would return a different source ID
- **THEN** recall fails before translation or illustration

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [preference-consent](../../changes/archive/2026-12-18-preference-consent/) · `python3 -B -m unittest test_preferences` checks personal statements, guests and mixed requests.
- [preference-memory](../../changes/archive/2026-12-18-preference-memory/) · `python3 -B -m unittest test_memory` checks normalization, reuse and rejection of invalid presets.
- [dinner-memory](../../changes/archive/2026-12-18-dinner-memory/) · `python3 -B verify_memory.py` checks recall, replacement, isolation and erasure in Chromium.
