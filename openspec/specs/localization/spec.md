# localization Specification

## Purpose

Return understandable recipes in the conversation language while preserving source identity and quantities.

## Requirements

### Requirement: Ingredient translation
When the ingredient translator is enabled, the local chat SHALL translate recognized ingredient lists automatically and validate the returned search terms.

#### Scenario: Spanish ingredient list
- **WHEN** the diner submits “Tengo salmón y brócoli”
- **THEN** only the ingredient phrase goes to the translator and the search uses the validated English terms

#### Scenario: Invalid output
- **WHEN** the translator returns an expression instead of individual ingredient terms
- **THEN** the lookup rejects the output

### Requirement: Hosted recipe translation
The hosted Spanish chat SHALL localize suggestion titles and selected recipes before display. It SHALL preserve the source ID and validate line counts and numeric quantities.

#### Scenario: Altered quantity
- **WHEN** the translated ingredient changes half a cup to one cup
- **THEN** the service rejects the altered amount and can retry the affected line with protected quantities

#### Scenario: Invalid result
- **WHEN** the service cannot validate the translation
- **THEN** the chat withholds the recipe instead of rendering an English draft

### Requirement: Illustration
The hosted chat SHALL request an illustration automatically after selection and verify the source ID before generating it.

#### Scenario: Image failure
- **WHEN** the illustration request fails
- **THEN** the diner can still read the selected recipe

#### Scenario: Image received
- **WHEN** the generated image loads
- **THEN** the chat labels the illustration as generated and attributes its usage to the selection

## Verification

Run these checks from the repository root with the [development setup](../../../DELIVERY.md#verify-changes).

- [ingredient-intent](../../changes/archive/2026-12-18-ingredient-intent/) · `python3 -B -m unittest test_intent` checks malformed terms and reservation limits.
- [automatic-ingredients](../../changes/archive/2026-12-18-automatic-ingredients/) · `bash .agents/skills/verify-tastyai/run.sh` checks the ingredient payload and verifies that replay does not repeat the charge.
- [localize-recipe](../../changes/archive/2026-12-18-localize-recipe/) · `python3 -B -m unittest test_intent test_ready` checks altered quantities, omitted lines and source identity.
- [ready-dinners](../../changes/archive/2026-12-18-ready-dinners/) · `python3 -B -m unittest test_ready` checks deadline boundaries and prevents an English draft on localization failure.
- [dish-image](../../changes/archive/2026-12-18-dish-image/) · `python3 -B -m unittest test_dish` checks prompt filtering, failed reservations and rejection of external image URLs.
