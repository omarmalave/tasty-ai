"""Stream the complete pinned snapshot into an immutable private search index."""
import csv
import json
import re
import sqlite3
import zlib
from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path

from recipes import HEADER, LOW, reported_minutes
from timing import REVIEWED, LOWER_CARB, ITALIAN_STYLE, INCOMPLETE, estimate

MEAT = re.compile(r"\b(?:chicken|beef|turkey|pork|ham|bacon|duck|meat|lamb|veal|sausage|pepperoni|prosciutto|salami|chorizo|fish|seafood|crab|tuna|salmon|shrimp|prawn|anchov\w*|bonito|dashi|oyster|clam|lobster|gelatin|lard|broth|stock|worcestershire|surimi|squid|scallop|mackerel|cod|steak|filet|ribs?|poultry|bouillon|sardine)\w*\b")
PLANT = re.compile(r"\b(?:vegetarian|vegan|tofu|cucumber|avocado|tomato|cabbage|carrot|spinach|lettuce|bean|edamame|eggplant|mushroom|zucchini|broccoli|lentil|chickpea|radish|seaweed|wakame|pepper|onion)s?\b")
CUISINES = 'japanese mexican indian thai greek korean french chinese spanish vietnamese mediterranean'.split()


def labels(title, food):
    tags = [c for c in CUISINES if c in title.split()]
    if re.search(r'\b(?:sunomono|hiyayakko|goma-?ae|onigiri|sushi|miso|soba|udon|teriyaki)\b', title):
        tags.append('japanese')
    if PLANT.search(food) and not MEAT.search(title + ' ' + food):
        tags.append('vegetarian')
    return ' '.join('tag' + t for t in set(tags))


def build(source, output, population=2231142):
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as folder, source.open(newline='', encoding='utf8') as stream:
        tmp = Path(folder) / 'catalog.db'
        with closing(sqlite3.connect(tmp)) as db:
            db.executescript("""
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            PRAGMA cache_size=-32000;
            CREATE TABLE recipes(id INTEGER PRIMARY KEY,title,payload,italian,low_carb,conflict,total_minutes);
            CREATE TABLE timing(id INTEGER PRIMARY KEY, minutes, estimated, cuisine, diet, priority);
            CREATE VIRTUAL TABLE terms USING fts5(title,ingredients,tags,content='');
            PRAGMA user_version=2;
            """)
            rows = csv.reader(stream, strict=True)
            if next(rows) != HEADER:
                raise ValueError('Unexpected header')
            count = 0
            for count, row in enumerate(rows, 1):
                _, name, raw, directions, link, origin, ner = row
                title = name.lower()
                ingredients, steps = json.loads(raw), json.loads(directions)
                food = ' '.join(ingredients).lower()
                italian = bool(re.search(r'\bitalian\b', title))
                low = bool(LOW.search(title))
                conflict = low and bool(re.search(r'\b(sugar|flour|rice|pasta)\b', food))
                total = reported_minutes(steps) if 'total' in directions.lower() else None
                payload = zlib.compress(json.dumps(row[2:], ensure_ascii=False).encode(), 1)
                db.execute('INSERT INTO recipes VALUES (?,?,?,?,?,?,?)',
                           (count, name, payload, italian, low, conflict, total))
                db.execute('INSERT INTO terms(rowid,title,ingredients,tags) VALUES (?,?,?,?)',
                           (count, name, food, labels(title, food)))
                if count not in INCOMPLETE and steps and ingredients:
                    minutes = total or (sum(REVIEWED[count]) if count in REVIEWED else
                                        assembly_time(name, raw, ingredients, steps, directions))
                    priority = 0 if count in REVIEWED and count != 549510 else 1 if total or count == 549510 else 2
                    db.execute('INSERT INTO timing VALUES (?,?,?,?,?,?)',
                               (count, minutes, total is None and minutes is not None,
                                italian or count in ITALIAN_STYLE, low or count in LOWER_CARB, priority))
                if count % 100000 == 0:
                    db.commit()
                    print(count, flush=True)
            if count != population:
                raise ValueError('Unexpected population')
            db.execute('CREATE INDEX timed ON timing(minutes) WHERE minutes IS NOT NULL')
            db.execute('CREATE INDEX diets ON timing(diet,cuisine)')
            db.execute('CREATE INDEX styles ON timing(cuisine,diet)')
            db.commit()
        tmp.replace(output)


def unpack(item):
    raw, steps, link, source, ner = json.loads(zlib.decompress(item.pop('payload')))
    item.update(ingredients=raw, directions=steps, link=link, source=source, ner=ner)


def vector_text(row):
    name, payload = row
    ner = json.loads(zlib.decompress(payload))[-1]
    return f"{name} {name} " + " ".join(json.loads(ner))


def fit_projection(db, output):
    import numpy as np
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer

    size = db.execute('SELECT count(*) FROM recipes').fetchone()[0]
    sample = np.random.default_rng(42).choice(size, min(size, 40000), replace=False)
    sql = 'SELECT title,payload FROM recipes'
    tfidf = TfidfVectorizer(min_df=6, max_df=.7, dtype=np.float32)
    svd = TruncatedSVD(n_components=128, random_state=42)
    svd.fit(tfidf.fit_transform(vector_text(db.execute(sql+' WHERE id=?', (int(i)+1,)).fetchone())
                               for i in sorted(sample)))
    np.savez(output, words=tfidf.get_feature_names_out().astype(str), idf=tfidf.idf_,
             axes=svd.components_)
    return tfidf, svd


def vectors(index, output):
    """One signed byte per latent dimension, addressed by one-based source ID."""
    import numpy as np
    from sklearn.preprocessing import normalize

    temp = output.with_suffix('.tmp')
    with closing(sqlite3.connect(index)) as db, temp.open('wb') as stream:
        tfidf, svd = fit_projection(db, output.with_suffix('.npz'))
        records = db.execute('SELECT title,payload FROM recipes ORDER BY id')
        while batch := records.fetchmany(2048):
            features = tfidf.transform(map(vector_text, batch))
            block = normalize(svd.transform(features))
            np.rint(block * 127).astype(np.int8).tofile(stream)
    temp.replace(output)


def similarities(path, seed):
    import numpy as np
    size = path.stat().st_size // 128
    if not 1 <= seed <= size:
        return []
    scores = np.empty(size, dtype=np.float32)
    with path.open('rb') as stream:
        stream.seek((seed-1)*128)
        target = np.fromfile(stream, dtype=np.int8, count=128).astype(np.float32)
        stream.seek(0)
        for start in range(0, size, 8192):
            batch = np.fromfile(stream, dtype=np.int8, count=8192*128).reshape(-1, 128)
            scores[start:start+len(batch)] = batch.astype(np.float32) @ target
    scores[seed-1] = -1
    return scores


def similar(path, seed):
    import numpy as np
    scores = similarities(path, seed)
    if not len(scores):
        return []
    k = min(len(scores), 8192)
    top = np.argpartition(-scores, k-1)[:k]
    top = top[scores[top] > 0]
    return (top[np.lexsort((top, -scores[top]))] + 1).tolist()


def assembly_time(name, raw, ingredients, steps, directions):
    minutes = estimate(name, ingredients, steps)
    if minutes is None and re.search(r"\b(?:salad|slaw|wrap|sandwich|sunomono)\b", name, re.I):
        normalized = re.sub(r'\brice (?:wine )?vinegar\b', 'vinegar', raw, flags=re.I)
        if normalized != raw and estimate(name, json.loads(normalized), steps):
            minutes = 5 * ((5 + len(ingredients) + 2 * len(steps) + 4) // 5)
    if minutes == 20 and len(ingredients) <= 7 and len(steps) <= 2 and len(directions) < 180:
        return 15
    return minutes


def meal_candidate(title, item, vegetarian):
    title = title.lower().strip()
    if re.search(r"\b(?:dressing|marinade|sauce|smoothie|dip|salsa|seasoning)\b", title) and " with " not in title:
        return False
    if re.search(r'"(?:14|12|34) (?:tea|table)spoon|\band"', item["ingredients"], re.I):
        return False
    if not vegetarian:
        return True
    evidence = " ".join([title, item["ingredients"], item["directions"]]).lower()
    return not MEAT.search(evidence) and not re.search(
        r"\b(?:octopus|mentsuyu|katsuobushi|ponzu|eel|venison|tilapia|haddock|trout|kimchi|pancetta|calamari)\b",
        evidence)


def title_words(title):
    return set(re.findall(r"[a-z]+", title.lower())) - {
        *CUISINES, "italian", "low", "carb", "carbs", "the", "a", "with", "and", "of", "in", "for"
    }
