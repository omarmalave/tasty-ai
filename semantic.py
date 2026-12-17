"""Optional local latent semantic analysis over title and ingredient evidence."""
import json
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

from importlib.util import find_spec

VECTORS = Path("outputs/semantic.npz")


PACKED = Path("outputs/catalog.i8")


def packed():
    from recipes import INDEX
    return PACKED.exists() and INDEX.exists() and PACKED.stat().st_mtime_ns >= INDEX.stat().st_mtime_ns


def available():
    from recipes import INDEX
    return (find_spec("numpy") is not None and (packed() or VECTORS.exists() and INDEX.exists()
            and VECTORS.stat().st_mtime_ns >= INDEX.stat().st_mtime_ns))


def build():
    import numpy as np
    from recipes import INDEX
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize

    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] == 2:
            from catalog import vectors
            return vectors(INDEX, PACKED)
        records = db.execute("SELECT id,title,ner FROM recipes ORDER BY id")
        ids, texts = zip(*((i, f"{title} {title} " + " ".join(json.loads(ner)))
                           for i, title, ner in records))
    sample = np.random.default_rng(42).choice(len(ids), min(len(ids), 12000), replace=False)
    tfidf = TfidfVectorizer(min_df=3, max_df=.7, dtype=np.float32)
    svd = TruncatedSVD(n_components=128, random_state=42)
    svd.fit(tfidf.fit_transform(texts[i] for i in sample))
    vectors = np.empty((len(ids), 128), dtype=np.float32)
    for start in range(0, len(ids), 1024):
        features = tfidf.transform(texts[start:start + 1024])
        vectors[start:start + 1024] = normalize(svd.transform(features))
    temp = VECTORS.with_suffix(".tmp.npz")
    np.savez(temp, ids=ids, vectors=vectors)
    temp.replace(VECTORS)
    print("Indexed", vectors.shape, "zero vectors", int((~vectors.any(axis=1)).sum()))


@lru_cache(maxsize=1)
def load_index(modified):
    import numpy as np
    with np.load(VECTORS, allow_pickle=False) as data:
        return data["ids"], data["vectors"]


def neighbors(seed):
    if not available():
        return []
    if packed():
        from catalog import similar
        return similar(PACKED, seed)
    ids, vectors = load_index(VECTORS.stat().st_mtime_ns)
    pos = ids.searchsorted(seed)
    if pos >= len(ids) or ids[pos] != seed:
        return []
    scores = vectors @ vectors[pos]
    scores[pos] = -1
    order = (-scores).argsort(kind="stable")
    return ids[order[scores[order] > 0]].tolist()


if __name__ == "__main__":
    build()
