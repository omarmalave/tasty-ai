# Interaction traces

## Sub-features
Per-turn usage, failure reporting and redacted export.

## How to get to it (user POV)
Submit a message, expand the turn trace and choose Export traces.

## Driving it with Playwright
Run the parent harness. verify_chat.py mocks one ingredient charge and checks the next selection costs zero. It also checks failed translation, download redaction and reset.

## Gotchas
The export button stays disabled during requests. The synthetic live translation check is separately metered.
