"""Offline RecipeNLG scan. Requires Python 3.12+ on Linux."""
import argparse
import csv
import hashlib
import itertools
import json
import platform
import random
import re
import resource
import sqlite3
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

HEADER = ["", "title", "ingredients", "directions", "link", "source", "NER"]
SHA = "f376ee0bb9f99f323761abf6270d453f4eff2002c3625d04cabcf8b57dca0803"
SOURCE = "https://huggingface.co/datasets/Mahimas/recipenlg"
REVISION = "38412addeaba309879c96f3129c47cb2f3d53791"
SEED = 42
DURATION = re.compile(
    r"\b(?:(total|prep|cook|rest)(?:aration|ing)?(?: time)?[ :]+)?"
    r"(\d+)\s*(minutes?|mins?|hours?|hrs?)\b")
LABEL = re.compile(r"\btotal(?: time\b|[ :]+\d+\s*(?:minutes?|mins?|hours?|hrs?)\b)")
METRICS = """italian low_carb hint diet_hint conflict dinner both joint prep cook rest step
total unknown_total ambiguous fast servings items unknown_yield""".split()


def evidence(title, ingredients, text):
    title, ingredients, text = title.lower(), ingredients.lower(), text.lower()
    flags = set()
    if re.search(r"\bitalian\b", title):
        flags.add("italian")
    if re.search(r"\blow[- ]carbs?\b", title):
        flags.add("low_carb")
    if "italian seasoning" in ingredients:
        flags.add("hint")
    if "cauliflower rice" in ingredients or "zucchini noodles" in ingredients:
        flags.add("diet_hint")
    if "low_carb" in flags and re.search(r"\b(sugar|flour|rice|pasta)\b", ingredients):
        flags.add("conflict")
    if re.search(r"\bdinner\b", title):
        flags.add("dinner")
    totals = []
    for kind, value, unit in DURATION.findall(text):
        if kind == "total":
            totals.append(int(value) * (60 if unit.startswith("h") else 1))
        else:
            flags.add(kind or "step")
    labels = len(LABEL.findall(text)) if "total" in text else 0
    if not labels:
        flags.add("unknown_total")
    elif labels != len(totals) or len(set(totals)) != 1 or not totals[0]:
        flags.add("ambiguous")
    else:
        flags.add("total")
        if totals[0] < 30:
            flags.add("fast")
    if "serv" in text and re.search(r"\bserves\s+\d+|\b\d+\s+servings?\b|\bservings?:? +\d+", text):
        flags.add("servings")
    if ("makes" in text or "yield" in text) and re.search(r"\b(?:makes|yields?)\s+\d+\s+(?:cookies|muffins|pieces|loaves|rolls)\b", text):
        flags.add("items")
    if not flags & {"servings", "items"}:
        flags.add("unknown_yield")
    if {"italian", "low_carb"} <= flags and "conflict" not in flags:
        flags.add("both")
        if "fast" in flags:
            flags.add("joint")
    return flags


def parse(row, errors, missing):
    if len(row) != len(HEADER):
        errors["width"] += 1
        return
    lists = []
    for field, raw in zip(HEADER, row):
        if not raw.strip():
            missing[field + ":blank"] += 1
        if field not in ("ingredients", "directions", "NER"):
            continue
        try:
            value = json.loads(raw) if raw.strip() else None
        except json.JSONDecodeError:
            errors[field] += 1
            continue
        if value is None:
            missing[field + ":missing_list"] += 1
            value = []
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            errors[field] += 1
            continue
        if not any(x.strip() for x in value):
            missing[field + ":empty"] += 1
        lists.append(value)
    if len(lists) == 3:
        return lists


def scan(reader, db, batch):
    if next(reader) != HEADER:
        raise ValueError("Unexpected RecipeNLG header")
    db.execute("CREATE TABLE seen (hash BLOB PRIMARY KEY) WITHOUT ROWID")
    db.execute("PRAGMA cache_size=-262144")
    hist = {k: Counter() for k in ("ingredients", "steps", "characters", "source")}
    coverage = Counter(dict.fromkeys(METRICS, 0))
    errors, missing = Counter(), Counter()
    rng = random.Random(SEED)
    sample = []
    examples = {}
    count = valid = distinct = eligible = 0
    for chunk in itertools.batched(reader, batch):
        for row in chunk:
            count += 1
            parsed = parse(row, errors, missing)
            if parsed is None:
                continue
            valid += 1
            ingredients, steps, entities = parsed
            title = row[1]
            text = " ".join(steps)
            food = " ".join(ingredients)
            hist["source"][row[5]] += 1
            hist["ingredients"][len(ingredients)] += 1
            hist["steps"][len(steps)] += 1
            hist["characters"][len(title) + len(food) + len(text)] += 1
            key = hashlib.sha256(json.dumps([title, ingredients, steps]).encode()).digest()
            if not db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (key,)).rowcount:
                continue
            distinct += 1
            if not (title.strip() and food.strip() and text.strip()):
                continue
            eligible += 1
            flags = evidence(title, food, text)
            coverage.update(flags)
            i = rng.randrange(eligible) if eligible > 2000 else eligible - 1
            record = (count, title, ingredients, text, entities, sorted(flags))
            for flag in flags & {"total", "both", "joint", "conflict", "ambiguous", "diet_hint"}:
                if len(examples.setdefault(flag, [])) < 5:
                    examples[flag].append(record)
            if eligible <= 2000:
                sample.append(record)
            elif i < 2000:
                sample[i] = record
        db.commit()
    rows = dict(input=count, valid=valid, malformed=count-valid,
                distinct=distinct, redundant=valid-distinct)
    return dict(rows=rows, histograms=hist, errors=errors, missing=missing,
                tokens=None, eligible=eligible, coverage=coverage, seed=SEED,
                rates={k: v/eligible if eligible else None for k,v in coverage.items()},
                sample=sample, examples=examples)


def run(path, out, batch, expected=None):
    if path.resolve() == out.resolve() or (out.exists() and out.samefile(path)):
        raise ValueError("Output must differ from input")
    out.write_text('{"complete": false}')
    start = time.perf_counter()
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if expected and expected != digest:
        raise ValueError("Snapshot digest mismatch")
    with path.open(encoding="utf-8", newline="") as f, closing(sqlite3.connect("")) as db:
        result = scan(csv.reader(f, strict=True), db, batch)
    result.update(sha256=digest, bytes=path.stat().st_size, schema=HEADER)
    if digest == SHA:
        result.update(source=SOURCE, revision=REVISION,
                      usage="Analysis, demo and redistribution unresolved. See PROFILING.md")
    report = dict(result, complete=False, batch=batch, python=platform.python_version(),
                  platform=platform.platform())
    out.write_text(json.dumps(report))
    elapsed = time.perf_counter() - start
    report.update(complete=True, seconds=elapsed, rows_per_second=result["rows"]["input"]/elapsed,
                  peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    temp = out.with_name(out.name + ".tmp")
    temp.write_text(json.dumps(report))
    temp.replace(out)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, default=1024)
    args = parser.parse_args()
    Path("outputs").mkdir(exist_ok=True)
    print(run(Path("data/RecipeNLG.csv"), Path("outputs/profile.json"), args.batch, SHA)["rows"])
