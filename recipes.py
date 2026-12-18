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


DURATION = r"(?:(\d{1,2}) hours? )?(\d{1,3}) min(?:utes?)?\.?"


def reported_minutes(steps):
    """Accept only reviewed metadata layouts, never component durations."""
    if not steps:
        return None
    lines = [s.strip().lower() for s in steps]
    text = " ".join(lines)
    if text.count("total") != 1 or re.search(r"overnight|exclud|not include", text):
        return None
    active = 0
    if len(lines) >= 2 and re.fullmatch(r"hands on: \d+ minutes", lines[0]):
        active = int(lines[0].split()[2])
        label = lines[1]
    elif match := re.fullmatch(r"work time: (\d+) minutes(total time: .+)", lines[0]):
        active = int(match[1])
        label = match[2]
    elif len(lines) >= 3 and lines[-3] == "preparation:" and (
            match := re.fullmatch(r"(\d+) minutes\. total time:", lines[-2])):
        active = int(match[1])
        label = "total time: " + lines[-1]
    elif lines[-1].startswith("total time"):
        label = lines[-1]
    else:
        return None
    match = re.fullmatch(r"total(?: time)?:? " + DURATION, label)
    if not match:
        return None
    hours, minutes = int(match[1] or 0), int(match[2])
    total = hours * 60 + minutes
    if (hours and minutes >= 60) or not 0 < total <= 1440 or active > total:
        return None
    return total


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
                db.execute("INSERT INTO recipes VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                           (i, *row[1:], "italian" in flags, "low_carb" in flags, "conflict" in flags,
                            reported_minutes(json.loads(row[3]))))
                db.execute("INSERT INTO terms(rowid,title,ingredients) VALUES (?,?,?)",
                           (i, row[1], food))
            from timing import enrich
            enrich(db)
            db.commit()
        tmp.replace(output)


def search(db, query="", *, italian=False, low_carb=False, under=None, limit=3, seed=None, estimates=False, ranker=None):
    words = re.findall(r"[^\W_]+", query)
    if query.strip() and not words:
        return []
    full = db.execute("PRAGMA user_version").fetchone()[0] == 2
    ranker = ranker if full and estimates else None
    columns = "r.*"
    sql = " FROM recipes r"
    if estimates:
        columns += ", t.minutes, t.estimated"
        sql += " JOIN timing t ON t.id=r.id"
    params = []
    scoped = full and seed is not None and (words or italian or low_carb or under)
    if scoped:
        from catalog import similarities
        from semantic import PACKED, packed
        if not packed():
            return []
        if not 1 <= seed <= PACKED.stat().st_size // 128:
            return []
    elif seed is not None:
        from semantic import neighbors
        ranks = {i: rank for rank, i in enumerate(ranker.neighbors(seed) if ranker else neighbors(seed))}
        db.create_function("similarity_rank", 1, ranks.get, deterministic=True)
        if full:
            sql += " JOIN json_each(?) n ON r.id=n.value"
            params.append(json.dumps(list(ranks)))
    categories = False
    broad = False
    if words:
        sql += " JOIN terms ON terms.rowid=r.id WHERE terms MATCH ?"
        if full:
            from catalog import CUISINES
            labels = {*CUISINES, "vegetarian"}
            categories = bool(set(words) & labels)
            broad = estimates and seed is None and not (under or italian or low_carb) and set(words) <= labels
            words = ["tag" + w if w in labels else w for w in words]
        params.append(" AND ".join(f'"{w}"' for w in words))
    else:
        sql += " WHERE 1"
    if seed is not None and not full:
        sql += " AND similarity_rank(r.id) IS NOT NULL"
    if italian:
        sql += " AND t.cuisine=1" if estimates else " AND r.italian=1"
    if low_carb:
        sql += " AND t.diet=1" if estimates else " AND r.low_carb=1"
    if under is not None:
        sql += " AND t.minutes < ?" if estimates else " AND r.total_minutes < ?"
        params.append(under)
    if scoped:
        from vector_store import MAX_IDS
        ids = []
        sql += " AND r.id != ?"
        params.append(seed)
        if ranker:
            select_ids = "SELECT r.id" + sql
            ids = [row[0] for row in db.execute(select_ids + " LIMIT ?", [*params, MAX_IDS+1])]
            if not ids:
                return []
        if ranker and len(ids) <= MAX_IDS:
            with PACKED.open("rb") as stream:
                stream.seek((seed-1)*128)
                vector = list(memoryview(stream.read(128)).cast("b"))
            scores = ranker.scores(vector, ids)
            # SQLite may evaluate related() before the other predicates.
            def score(i):
                return scores.get(i, 0)
        else:
            if ranker:
                ranker.engine = "local"
            scores = similarities(PACKED, seed)
            def score(i):
                return scores[i-1]

        from catalog import title_words
        original = title_words(db.execute("SELECT title FROM recipes WHERE id=?", (seed,)).fetchone()[0])

        def hybrid(i, title):
            other = title_words(title)
            overlap = len(original & other) / max(1, len(original | other))
            return -(float(score(i)) / 127**2 + 0.65 * overlap)

        db.create_function("hybrid_rank", 2, hybrid, deterministic=True)
        db.create_function("related", 1, lambda i: int(score(i) > 0), deterministic=True)
        sql += " AND related(r.id)"
    sql += " ORDER BY r.conflict, "
    if estimates and seed is None:
        if under:
            sql += "t.priority, t.minutes, "
        else:
            sql += "r.italian DESC, " if italian else ""
            sql += "r.low_carb DESC, " if low_carb else ""
            if italian and low_carb:
                sql += "t.priority, "
    if seed is not None:
        sql += "hybrid_rank(r.id,r.title), " if scoped else "similarity_rank(r.id), "
    elif words:
        sql += "bm25(terms, 5, 1, 1), "
    diversify = estimates and (full or under is not None)
    sql += "r.id LIMIT ?"
    depth = limit * (12 if categories else 3) if diversify else limit
    if ranker and seed is None:
        columns += ", t.priority"
        depth = max(depth, 48)
    params.append(depth)
    sql = "SELECT " + columns + sql

    def candidates():
        if broad:
            # Prefer main dishes before unrestricted matches such as pickles.
            mains = ("title:(lasagna OR stew OR chili OR burger OR curry OR pasta OR soup "
                     "OR tacos OR risotto OR noodles OR enchiladas OR pizza OR omelette)")
            if words == ["tagvegetarian"]:
                mains += " AND title:vegetarian"
            yield [params[0] + " AND " + mains, params[1]]
        yield params

    def records():
        for arguments in candidates():
            cur = db.execute(sql, arguments)
            names = [d[0] for d in cur.description]
            rows = [dict(zip(names, row)) for row in cur]
            if ranker and seed is None:
                text = " ".join([query, "italian" if italian else "", "low carb" if low_carb else ""])
                rows = ranker.rerank(rows, text, italian, low_carb, under is not None)
            for row in rows:
                row.pop("priority", None)
                yield row

    result = []
    seen_titles = set()
    if ranker and seed is not None:
        source = db.execute("SELECT title FROM recipes WHERE id=?", (seed,)).fetchone()
        if source:
            seen_titles.add(source[0].strip().casefold())
    for item in records():
        if diversify:
            title = item["title"].strip().casefold()
            if title in seen_titles:
                continue
        if full:
            from catalog import meal_candidate, unpack
            unpack(item)
            if estimates and categories and not meal_candidate(title, item, "tagvegetarian" in words):
                continue
        if diversify:
            seen_titles.add(title)
        for field in ("ingredients", "directions", "ner"):
            item[field] = json.loads(item[field])
        if estimates:
            item["total_minutes"] = item.pop("minutes")
        result.append(item)
        if len(result) == limit:
            break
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
