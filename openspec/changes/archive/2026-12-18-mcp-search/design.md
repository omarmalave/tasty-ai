## Decisions

Keep orchestration, candidate evaluation and paid calls outside MCP. Expose search_recipes only. Reuse one session per HTTP server and pass only normalized search parameters. Keep the server on loopback. Use the installed 1.x SDK with a blocking portal for synchronous HTTP. Trace call counts and latency in memory without storing messages. Fail closed on MCP errors.
