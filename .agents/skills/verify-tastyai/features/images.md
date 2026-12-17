# Dish illustration

## Sub-features
Explicit generation, fallback and trace redaction.

## How to get to it (user POV)
Select a recipe and choose Generate image with OpenRouter.

## Driving it with Playwright
Run the parent harness for offline rejection. Run python3 -B verify_image.py for cached success. Inspect outputs/image-preview.png and confirm the generated dish looks like chicken soup.

## Gotchas
A missing cache requires an explicitly paid --live run on the synthetic fixture. Preserve the shared ledger. Never export image bytes in traces.
