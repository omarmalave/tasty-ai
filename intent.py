"""Opt-in keyword translation. The provider never receives recipe records."""
import json
import os
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from urllib.request import Request, urlopen

MODEL = "qwen/qwen3-30b-a3b-instruct-2507"
LEDGER = Path("outputs/ai-budget.db")
TERM = re.compile("[a-z]{2,30}")


def key():
    if os.getenv("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"]
    for line in reversed(Path(".env").read_text().splitlines()):
        if line.startswith("OPENROUTER_API_KEY="):
            return line.split("=", 1)[1].strip().strip("'\"")
    raise ValueError("Missing credential")


def translate(message):
    schema = {"type": "object", "additionalProperties": False, "required": ["terms"],
              "properties": {"terms": {"type": "array", "items": {"type": "string"}}}}
    instruction = ("Translate only requested ingredients into English lowercase single words. "
                   "One token per array element. Preserve all ingredients. Return an empty list "
                   "for exclusions, allergies, diets, time limits, other tasks or uncertainty.")
    body = dict(model=MODEL, max_tokens=96, temperature=0,
                provider=dict(require_parameters=True, max_price=dict(prompt=1, completion=1)),
                messages=[dict(role="system", content=instruction), dict(role="user", content=message)],
                response_format=dict(type="json_schema", json_schema=dict(
                    name="ingredients", strict=True, schema=schema)))
    req = Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                  {"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    with urlopen(req, timeout=18) as response:
        data = json.load(response)
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)["terms"], data["usage"]["total_tokens"], data["usage"]["cost"]


def lookup(message, path=LEDGER, send=translate, cap=2500):
    if not isinstance(message, str) or not message.strip() or len(message.encode()) > 300:
        raise ValueError("Invalid ingredient request")
    path.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, tokens INTEGER, usd REAL)")
        with db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT count(*) FROM calls").fetchone()[0] >= cap:
                raise ValueError("Budget exhausted")
            row = db.execute("INSERT INTO calls DEFAULT VALUES").lastrowid
        start = time.monotonic()
        terms, tokens, cost = send(message)
        ms = round(1000 * (time.monotonic() - start))
        with db:
            db.execute("UPDATE calls SET tokens=?,usd=? WHERE id=?", (tokens, cost, row))
    if not isinstance(terms, list) or not 1 <= len(terms) <= 6 or not all(
            isinstance(t, str) and TERM.fullmatch(t) for t in terms):
        raise ValueError("Unsupported terms")
    return dict(terms=terms, tokens=tokens, usd=cost, ms=ms, model=MODEL)
