"""Build and query the private RecipeNLG lexical baseline."""
import argparse
import csv
import hashlib
import json
import random
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from profile_recipes import HEADER, SHA, evidence

SOURCE = Path("data/RecipeNLG.csv")
INDEX = Path("outputs/recipes.db")
LOW = re.compile(r"\blow[- ]carbs?\b", re.I)


def build(source, output, size=50000, population=2231142):
    if source.resolve() == output.resolve():
        raise ValueError("Separate input and output required")
    order = random.Random(42).sample(range(1, population + 1), size)
    wanted = set(order)
    rare, sample = {}, {}
    with source.open(newline="", encoding="utf-8") as f:
        rows = csv.reader(f, strict=True)
        if next(rows) != HEADER:
            raise ValueError("Unexpected schema")
        count = 0
        for count, row in enumerate(rows, 1):
            if LOW.search(row[1]):
                rare[count] = row
            elif count in wanted:
                sample[count] = row
    if count != population or len(rare) > size:
        raise ValueError("Unexpected population or excessive priority rows")
    selected = dict(rare)
    seen = {(r[1], r[2], r[3]) for r in rare.values()}
    for i in order:
        if len(selected) == size:
            break
        if i in sample:
            r = sample[i]
            key = (r[1], r[2], r[3])
            if key not in seen:
                selected[i] = r
                seen.add(key)
    if len(seen) != size:
        raise ValueError("Insufficient distinct records")
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder) / "index.db"
        with closing(sqlite3.connect(tmp)) as db:
            db.execute("""CREATE TABLE recipes(id INTEGER PRIMARY KEY, title, ingredients,
                       directions, link, source, ner, italian, low_carb, conflict, total_minutes)""")
            db.execute("CREATE VIRTUAL TABLE terms USING fts5(title, ingredients)")
            for i, row in sorted(selected.items()):
                food = " ".join(json.loads(row[2]))
                flags = evidence(row[1], food, "")
                db.execute("INSERT INTO recipes VALUES (?,?,?,?,?,?,?,?,?,?,NULL)",
                           (i, *row[1:], "italian" in flags, "low_carb" in flags, "conflict" in flags))
                db.execute("INSERT INTO terms(rowid,title,ingredients) VALUES (?,?,?)",
                           (i, row[1], food))
            db.commit()
        tmp.replace(output)


def search(db, query="", *, italian=False, low_carb=False, under=None, limit=3, seed=None):
    words = re.findall(r"[^\W_]+", query)
    if query.strip() and not words:
        return []
    sql = "SELECT r.* FROM recipes r"
    params = []
    if seed is not None:
        from semantic import neighbors
        ranks = {i: rank for rank, i in enumerate(neighbors(seed))}
        db.create_function("similarity_rank", 1, ranks.get, deterministic=True)
    if words:
        sql += " JOIN terms ON terms.rowid=r.id WHERE terms MATCH ?"
        params.append(" AND ".join(f'"{w}"' for w in words))
    else:
        sql += " WHERE 1"
    if seed is not None:
        sql += " AND similarity_rank(r.id) IS NOT NULL"
    sql += """ AND r.italian >= ? AND r.low_carb >= ?
               AND (? IS NULL OR r.total_minutes < ?) ORDER BY r.conflict, """
    if seed is not None:
        sql += "similarity_rank(r.id), "
    elif words:
        sql += "bm25(terms, 5, 1), "
    cur = db.execute(sql + "r.id LIMIT ?", [*params, italian, low_carb, under, under, limit])
    names = [d[0] for d in cur.description]
    result = []
    for record in cur:
        item = dict(zip(names, record))
        for field in ("ingredients", "directions", "ner"):
            item[field] = json.loads(item[field])
        result.append(item)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="")
    for flag in ("build", "italian", "low-carb"):
        parser.add_argument("--" + flag, action="store_true")
    parser.add_argument("--under", type=int)
    args = parser.parse_args()
    if args.build:
        with SOURCE.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
                parser.error("Unexpected snapshot")
        build(SOURCE, INDEX)
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        for hit in search(db, args.query, italian=args.italian, low_carb=args.low_carb, under=args.under):
            print(hit["id"], hit["title"], "review" if hit["conflict"] else "")
