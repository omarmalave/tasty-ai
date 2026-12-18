"""Local MCP transport for bounded recipe retrieval."""
import os
import sqlite3
import sys
from contextlib import closing, contextmanager
from datetime import timedelta
from pathlib import Path

from anyio.from_thread import start_blocking_portal
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from recipes import INDEX, search
from vector_store import ENV, Ranker
from semantic import PACKED, packed

server = FastMCP("TastyAI", log_level="WARNING")


@server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def search_recipes(query: str = "", italian: bool = False, low_carb: bool = False,
                   under: int | None = None, limit: int = 3, seed: int | None = None,
                   estimates: bool = False) -> dict[str, list[dict] | str]:
    """Find local RecipeNLG records by English terms, title cues and optional similar source ID."""
    if not 1 <= limit <= 24 or len(query) > 300:
        raise ValueError("Invalid search bounds")
    if (under is not None and not 1 <= under <= 1440) or (seed is not None and not 1 <= seed <= 2231142):
        raise ValueError("Invalid time or source ID")
    ranker = Ranker(PACKED) if estimates and packed() and all(os.getenv(k) for k in ENV) else None
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        rows = search(db, query, italian=italian, low_carb=low_carb, under=under,
                      limit=limit, seed=seed, estimates=estimates, ranker=ranker)
    return {"recipes": rows, "engine": ranker.engine if ranker else "local"}


@contextmanager
def connect():
    script = Path(__file__).resolve()
    env = {k: os.environ[k] for k in ENV if k in os.environ}
    if env:
        env.update({k: os.environ[k] for k in ("HTTPS_PROXY", "NO_PROXY", "SSL_CERT_FILE") if k in os.environ})
    params = StdioServerParameters(command=sys.executable, args=["-B", str(script)],
                                   cwd=script.parent, env={"OPENBLAS_NUM_THREADS": "1", **env})
    with start_blocking_portal() as portal:
        wrap = portal.wrap_async_context_manager
        with wrap(stdio_client(params)) as streams, wrap(ClientSession(*streams)) as session:
            portal.call(session.initialize)
            tools = portal.call(session.list_tools).tools
            if [t.name for t in tools] != ["search_recipes"] or not tools[0].annotations.readOnlyHint:
                raise RuntimeError("Unexpected recipe tool manifest")

            def call(**arguments):
                return portal.call(session.call_tool, "search_recipes", arguments, timedelta(seconds=8))

            yield call


if __name__ == "__main__":
    server.run(transport="stdio")
