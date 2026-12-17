# Protected preview

## Sub-features
Authentication, same-origin requests, blocked provider calls and local search.

## How to get to it (user POV)
Sign in, request an Italian dinner and choose the second option.

## Driving it with Playwright
Run python3 -B verify_preview.py after the baseline harness. Both widths must reach ID 1105854 and related dishes without provider buttons. Run python3 -B -m unittest test_preview to check denied paths.

## Gotchas
The TLS server and credentials are disposable. The host mapping stays local. Do not interpret this as a remote deployment.
