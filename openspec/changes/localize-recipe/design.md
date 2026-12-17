## Decisions

Replay selection server-side before translation. Send only title, ingredients and steps as a flat ordered array for translation using a zero-data-retention route. Cap the serialized payload at 5000 bytes and completion at 2048 tokens. Reuse the one-cent reservation. Require matching length and numeric expressions per line. This cannot prove semantic accuracy or detect every unit change. Keep original text accessible.
