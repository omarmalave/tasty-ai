## Why
A full vector scan competes with chat requests for memory and CPU. The initial search also needs a relevance signal beyond token matches.
## What Changes
Use a private Qdrant collection for vector retrieval and ranking. Keep required filters and source content in SQLite. Provide a resumable import, query-only service access and a local fallback.
## Impact
One additional network dependency. Compare results, latency and filter compliance before enabling the remote path.
