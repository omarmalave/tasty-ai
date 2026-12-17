## Decisions

Use TF-IDF of titles and extracted ingredients, then truncated SVD and normalized cosine similarity. Fit a seeded subset, project in batches, keep vectors private. Only rank candidates allowed by existing constraints. Fall back to ordinary chat if no index exists. This models co-occurrence, not nutrition.
