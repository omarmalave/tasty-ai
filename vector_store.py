"""Qdrant transport for the signed 128-dimensional RecipeNLG projection."""
import hashlib
import math
import os
import re
from functools import lru_cache
from urllib.parse import urlsplit

import httpx

DIM = 128
ENV = ("QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION")
MAX_IDS = 4096


def collection(path):
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return "tastyai_" + digest[:16]


def connect(url, key, timeout):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not (parsed.hostname or "").endswith(".cloud.qdrant.io")
            or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path not in ("", "/") or parsed.port not in (None, 6333) or not key):
        raise ValueError("Expected a Qdrant Cloud HTTPS endpoint and database key")
    return httpx.Client(base_url=url, headers={"api-key": key}, timeout=timeout)


@lru_cache(maxsize=1)
def projection(path):
    import numpy as np
    with np.load(path, allow_pickle=False) as data:
        return {word: i for i, word in enumerate(data["words"])}, data["idf"], data["axes"]


def encode(text, path):
    import numpy as np
    words, idf, axes = projection(path)
    ids = [words[w] for w in re.findall(r"\b\w\w+\b", text.lower()) if w in words]
    if ids:
        vector = axes[:, ids] @ idf[ids]
        norm = np.linalg.norm(vector)
        if norm > 0:
            return np.rint(vector * (127 / norm)).astype(int).tolist()


@lru_cache(maxsize=1)
def remote():
    url, key, name = (os.getenv(k) for k in ENV)
    if not re.fullmatch(r"tastyai_[0-9a-f]{16}", name or ""):
        raise ValueError("Invalid collection")
    return connect(url, key, 1.5), "/collections/" + name + "/points/query"


@lru_cache(maxsize=1)
def check_space(path):
    client, endpoint = remote()
    ids = [1, 1234, 55555, path.stat().st_size // DIM]
    response = client.post(endpoint.removesuffix("/query"), json=dict(
        ids=ids, with_vector=True, with_payload=False))
    response.raise_for_status()
    anchors = {row["id"]: row["vector"] for row in response.json()["result"]}
    with path.open("rb") as source:
        for i in ids:
            source.seek((i - 1) * DIM)
            local = memoryview(source.read(DIM)).cast("b")
            if any(abs(a - b) > 1 for a, b in zip(local, anchors[i], strict=True)):
                raise ValueError("Remote and local projections differ")


def query_points(vector, ids):
    client, endpoint = remote()
    body = dict(query=vector, limit=len(ids) if ids else 512, with_payload=False,
                with_vector=False, params={"exact": True})
    if ids:
        body["filter"] = {"must": [{"has_id": ids}]}
    response = client.post(endpoint, json=body, timeout=1.5 if ids else 4.5)
    response.raise_for_status()
    points = response.json()["result"]["points"]
    scores = {int(p["id"]): float(p["score"]) for p in points}
    if (not scores or (ids and set(scores) != set(ids))
            or any(not math.isfinite(v) for v in scores.values())):
        raise ValueError("Incomplete Qdrant response")
    return scores


class Ranker:
    def __init__(self, path):
        self.path = path
        self.engine = "sqlite"

    def scores(self, vector, ids):
        import numpy as np
        if len(ids) <= MAX_IDS:
            try:
                check_space(self.path)
                scores = query_points(vector, ids)
                self.engine = "qdrant"
                return scores
            except (httpx.HTTPError, KeyError, TypeError, ValueError, OverflowError):
                pass
        self.engine = "local"
        data = np.memmap(self.path, dtype=np.int8, mode="r").reshape(-1, DIM)
        values = data[np.asarray(ids)-1].astype(np.int32) @ np.asarray(vector, dtype=np.int32)
        return dict(zip(ids, values.tolist()))

    def rerank(self, rows, text, italian, low, timed):
        source = self.path.with_suffix(".npz")
        if not rows or not source.exists():
            return rows
        vector = encode(text, source)
        if not vector:
            return rows
        ids = [row["id"] for row in rows]
        scores = self.scores(vector, ids)
        positions = {i: pos for pos, i in enumerate(ids)}

        def rank(row):
            i = row["id"]
            if timed:
                tier = (row["priority"], row["minutes"])
            else:
                tier = (-row["italian"] if italian else 0, -row["low_carb"] if low else 0,
                        row["priority"] if italian and low else 0)
            relevance = 1 / (1 + positions[i] / 5) + 0.45 * scores[i] / 127**2
            return row["conflict"], tier, -relevance, i

        return sorted(rows, key=rank)

    def neighbors(self, seed):
        try:
            check_space(self.path)
            scores = query_points(seed, None)
            self.engine = "qdrant"
            return sorted((i for i, score in scores.items() if i != seed and score > 0),
                          key=lambda i: (-scores[i], i))
        except (httpx.HTTPError, KeyError, TypeError, ValueError, OverflowError):
            from catalog import similar
            self.engine = "local"
            return similar(self.path, seed)
