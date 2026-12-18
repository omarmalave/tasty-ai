"""Read-only comparison of the deployed vector collection and the local catalog."""
import json
import os
import sqlite3
from contextlib import closing
from unittest.mock import patch

from recipes import INDEX, search
from semantic import PACKED
from vector_store import ENV, Ranker, remote

QUERIES = """chicken lemon,shrimp garlic,chicken rice,tomato basil,eggplant parmesan,butter chicken,
salmon dill,pork chops,chocolate cake,beef stew,potato soup,vegan tofu,tomato soup,carrot cake,
apple pie,spinach salad,cheese pasta,fish tacos,butternut squash,peanut butter,tuna salad,
banana bread,black bean,red pepper,mushroom risotto,chicken parmesan,chicken broccoli,egg salad,
lemon garlic,beef broccoli""".replace("\n", "").split(",")


def compare(db, **options):
    ranker = Ranker(PACKED)
    online = search(db, estimates=True, ranker=ranker, **options)
    if ranker.engine != "qdrant":
        raise ValueError(f"Remote scoring unavailable for {options}")
    with patch("vector_store.query_points", side_effect=ValueError("Simulated outage")):
        offline = search(db, estimates=True, ranker=Ranker(PACKED), **options)
    if online != offline:
        raise ValueError(f"Replay mismatch for {options}")
    return online


def verify(db):
    client, endpoint = remote()
    response = client.post(endpoint.removesuffix("/query")+"/count", json={"exact": True})
    response.raise_for_status()
    count = response.json()["result"]["count"]
    if count != db.execute("SELECT count(*) FROM recipes").fetchone()[0]:
        raise ValueError("Incomplete import")
    changes = []
    matches = [0, 0]
    totals = [0, 0]
    for query in QUERIES:
        baseline = search(db, query, estimates=True)
        hybrid = compare(db, query=query)
        if baseline != hybrid:
            changes.append(query)
        for i, results in enumerate((baseline, hybrid)):
            totals[i] += len(results)
            matches[i] += sum(all(w in row["title"].lower().split() for w in query.split())
                              for row in results)
    timed = dict(italian=True, low_carb=True, under=31)
    choices = compare(db, **timed)
    if len(choices) < 2 or not all(0 < row["total_minutes"] <= 30 for row in choices):
        raise ValueError("Time constraint failed")
    for options in (timed, {}):
        seed = choices[1]["id"]
        related = compare(db, seed=seed, **options)
        if not related or any(r["id"] == seed for r in related):
            raise ValueError("Invalid neighbors")
    scoped = dict(query="japanese vegetarian", under=20)
    first = compare(db, **scoped)[0]["id"]
    alternatives = compare(db, seed=first, **scoped)
    if not alternatives or any(r["id"] == first or r["total_minutes"] >= 20 for r in alternatives):
        raise ValueError("Scoped neighbor regression")
    print(json.dumps(dict(points=count, queries=len(QUERIES), changed=changes,
                          title_matches=matches, totals=totals)))


if __name__ == "__main__":
    if not all(os.getenv(k) for k in ENV):
        raise SystemExit("Configure read-only Qdrant access first")
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        verify(db)
