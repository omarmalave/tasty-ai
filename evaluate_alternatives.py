"""Offline comparison of the production similarity ranking and lexical overlap."""
import csv
import hashlib
import json
import re
import sqlite3
import zlib
from contextlib import closing
from statistics import mean

from alternative_cases import FAMILIES
from chat import review_candidates
from recipes import HEADER, INDEX, SHA, SOURCE, search


def lexical(pool, seed):
    words = pool[seed]
    return sorted((i for i in pool if i != seed),
                  key=lambda i: (-len(words & pool[i]) / len(words | pool[i]), i))[:3]


def recall(ids, family, seed):
    relevant = set(family) - {seed}
    if len(ids) != 3 or len(set(ids)) != 3 or seed in ids:
        raise ValueError("Invalid alternative list")
    return len(relevant.intersection(ids)) / len(relevant)


def compare(db):
    pools = {}
    checked = set()
    scores = []
    for name, (flag, family) in FAMILIES.items():
        if flag not in pools:
            if db.execute("PRAGMA user_version").fetchone()[0] == 2:
                rows = ((i, title, json.loads(zlib.decompress(data))[-1]) for i, title, data in
                        db.execute(f"SELECT id,title,payload FROM recipes WHERE {flag}=1 AND conflict=0"))
            else:
                rows = db.execute(f"SELECT id,title,ner FROM recipes WHERE {flag}=1 AND conflict=0")
            pools[flag] = {
                i: set(re.findall(r"\w+", (title + " " + " ".join(json.loads(ner))).lower()))
                for i, title, ner in rows
            }
        pool = pools[flag]
        group = []
        for seed in family:
            cards, _ = review_candidates(lambda *a, **kw: search(db, *a, **kw),
                                         "", seed=seed, **{flag: True})
            ranked = [card["id"] for card in cards]
            baseline = lexical(pool, seed)
            if not set(ranked) <= pool.keys():
                raise ValueError("Filter violation")
            checked.update([seed, *baseline, *ranked])
            group.append((recall(baseline, family, seed), recall(ranked, family, seed)))
        scores.extend(group)
        print(name, len(group), *[round(mean(column), 4) for column in zip(*group)])
    overall = tuple(map(mean, zip(*scores)))
    print("Mean recall@3 (lexical, semantic)", *overall, flush=True)
    return checked, overall


def audit(db, ids, source=SOURCE):
    pending = set(ids)
    with source.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file, strict=True)
        if next(reader) != HEADER:
            raise ValueError("Unexpected schema")
        for i, row in enumerate(reader, 1):
            if i in pending:
                if db.execute("PRAGMA user_version").fetchone()[0] == 2:
                    title, data = db.execute("SELECT title,payload FROM recipes WHERE id=?", (i,)).fetchone()
                    stored = (title, *json.loads(zlib.decompress(data)))
                else:
                    stored = db.execute("SELECT title,ingredients,directions,link,source,ner FROM recipes WHERE id=?",
                                        (i,)).fetchone()
                if stored != tuple(row[1:]):
                    raise ValueError(f"Source mismatch at {i}")
                pending.remove(i)
                if not pending:
                    break
    if pending:
        raise ValueError("Missing source IDs")
    print("Verified unique records", len(ids))


if __name__ == "__main__":
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        ids, (baseline, semantic) = compare(db)
        with SOURCE.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != SHA:
                raise ValueError("Unexpected snapshot")
        audit(db, ids)
        if semantic < baseline:
            raise SystemExit("Semantic ranking below lexical baseline")
