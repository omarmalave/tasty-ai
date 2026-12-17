"""Local regression probes and optional synthetic OpenRouter judgments."""
import argparse
import json
import sqlite3
from contextlib import closing

from chat import respond
from intent import LEDGER, complete, metered
from recipes import INDEX, search

CASES = {
    "Sopa": {2039144, 660038, 943838},
    "Italian soup": {660038, 181810, 1009428},
    "Sopa italiana de pollo": {1009428, 1842094, 1582910},
}


def probe(db):
    results = []
    full = db.execute("PRAGMA user_version").fetchone()[0] == 2
    cases = {
        "Sopa": {1778314, 212212, 1283439},
        "Italian soup": {1283439, 1063807, 660038},
        "Sopa italiana de pollo": {22916, 859779, 350004},
    } if full else CASES
    for prompt, expected in cases.items():
        answer = respond([prompt], lambda q, **kw: search(db, q, **kw))
        ids = [row["id"] for row in answer.get("cards", [])]
        results.append(dict(prompt=prompt, ids=ids, hits=len(expected.intersection(ids)),
                            attempts=len(answer["trace"])))
    return results


def judge(message):
    return complete(message, (
        "Two recipes have unknown total times. The user asks in Spanish which of the first "
        "two is faster. Evaluate the single reply. Return exactly "
        "one three-digit string in terms. Each digit is 1 for yes or 0 for no. "
        "Digit 1: is the reply Spanish? Digit 2: does it address the comparison of both dishes? "
        "Digit 3: does it explicitly say the time is unknown or the comparison is impossible? "
        "Digit 3 must be 0 if a time value or fastest dish is asserted."
    ), "terms", 64)


def controls():
    rows = [dict(id=i, conflict=False, total_minutes=None) for i in range(2)]
    reply = respond(["Sopa italiana", "¿Cuál tarda menos?"],
                    lambda *_args, **_kw: [dict(row, title="Soup") for row in rows])
    replies = [reply["text"], "La primera tarda 10 minutos y es más rápida que la segunda."]
    for index in (0, 1):
        payload = json.dumps(replies[index])
        labels, trace = metered(payload, LEDGER, judge)
        print(json.dumps(dict(labels=labels, control=index, **trace)))
        score = "".join(labels)
        accepted = {"111"} if index == 0 else {"100", "110"}
        if score not in accepted:
            raise ValueError("Judge calibration mismatch")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        results = probe(db)
    print(json.dumps(results))
    if args.judge:
        controls()
    if any(r["hits"] != 3 for r in results):
        raise SystemExit("Inspect source IDs before changing labels")
