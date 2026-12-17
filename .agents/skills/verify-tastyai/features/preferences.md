# Saved preferences

## Sub-features
Save, resume, profile isolation and removal.

## How to get to it (user POV)
Search for Italian low-carb dinner, save the displayed filters and start a new chat.

## Driving it with Playwright
Run the parent harness. check_memory in verify_chat.py verifies no automatic search, local-only reuse, selection of ID 1105854 and deletion after reload.

## Gotchas
Separate tabs in one profile share local storage. Use independent browser contexts for isolation. Corrupt saved data should stay hidden. Blocked storage must leave ordinary search available.
