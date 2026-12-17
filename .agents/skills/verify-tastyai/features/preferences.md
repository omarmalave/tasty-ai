# Saved preferences

## Sub-features
Save, resume, profile isolation and removal.

## How to get to it (user POV)
Search for Italian low-carb dinner, save the displayed filters and start a new chat.

## Driving it with Playwright
Run the parent harness. check_memory in verify_chat.py verifies no automatic search, local-only reuse, selection of ID 1105854 and deletion after reload.

## Gotchas
Separate tabs in one profile share local storage. Use independent browser contexts for isolation. Corrupt saved data should stay hidden. Blocked storage must leave ordinary search available.

On the full index run python3 -B verify_memory.py with fresh vectors. Require both widths. The hosted route must save a 20-minute filter, update it to 25, persist a like, isolate browser profiles, retrieve alternatives without the source, reject a changed ID before presentation, and remove the event. The source ID is checked by the server. Storage belongs to a browser profile, not an authenticated identity.

The same hosted verification checks first-person preference suggestions. A temporary request must produce no suggestion. A lasting diet with a one-time cuisine and deadline must propose only the diet. Require confirmation before saving, dismissal without replacement, explicit replacement, and no write after ignoring an English prompt.
