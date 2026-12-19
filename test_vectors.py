import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx

from recipes import INDEX, search
from semantic import PACKED
from vector_store import Ranker, connect, query_points


class VectorTests(unittest.TestCase):
    def test_credentials_stay_on_cloud_endpoint(self):
        for url in ("http://x.cloud.qdrant.io", "https://x.cloud.qdrant.io.example.com",
                    "https://example.com", "https://secret@x.cloud.qdrant.io"):
            with self.assertRaises(ValueError):
                connect(url, "unused", 1)

    def test_filter_and_incomplete_results(self):
        def respond(request):
            data = json.loads(request.content)
            self.assertEqual(data["filter"]["must"], [{"has_id": [1, 3]}])
            self.assertFalse(data["with_payload"])
            return httpx.Response(200, json={"result": {"points": [{"id": 1, "score": 10}]}})
        with httpx.Client(transport=httpx.MockTransport(respond)) as client:
            with patch("vector_store.remote", return_value=(client, "https://example.test/query")):
                with self.assertRaises(ValueError):
                    query_points([1]*128, [1, 3])

    def test_offline_ranking_uses_signed_dot_product(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/"catalog.i8"
            path.write_bytes(bytes([255, 3])*64 + bytes([1, 1])*64)
            with patch("vector_store.check_space", side_effect=httpx.ReadTimeout("timeout")):
                ranker = Ranker(path)
                self.assertEqual(ranker.scores([2, 3]*64, [1, 2]), {1: 448, 2: 320})
                self.assertEqual(ranker.engine, "local")

    def test_query_changes_order_within_tier(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/"catalog.i8"
            path.with_suffix(".npz").touch()
            rows = [dict(id=i, conflict=False, priority=1, minutes=m)
                    for i, m in [(1, 15), (2, 15), (3, 25)]]
            with patch("vector_store.encode", return_value=[1]*128), patch(
                    "vector_store.check_space"), patch("vector_store.query_points",
                    return_value={1: 0, 2: 15000, 3: 16000}):
                ranker = Ranker(path)
                result = ranker.rerank(rows, "soup", False, False, True)
                self.assertEqual([r["id"] for r in result], [2, 1, 3])
                self.assertEqual(ranker.engine, "qdrant")

    @unittest.skipUnless(INDEX.exists() and PACKED.exists(), "Full catalog required")
    def test_scoped_neighbors(self):
        with closing(sqlite3.connect(INDEX)) as db, patch("vector_store.check_space"), patch(
                "vector_store.query_points", side_effect=lambda v, ids: {i: 80 for i in ids}) as query:
            if db.execute("PRAGMA user_version").fetchone()[0] != 2:
                self.skipTest("Pilot catalog")
            seed = search(db, italian=True, low_carb=True, under=31, estimates=True)[0]["id"]
            rows = search(db, estimates=True, ranker=Ranker(PACKED), seed=seed,
                          italian=True, low_carb=True, under=31)
            self.assertNotIn(seed, query.call_args.args[1])
            self.assertTrue(rows)
            for row in rows:
                self.assertLessEqual(row["total_minutes"], 30)
                self.assertEqual(db.execute("SELECT cuisine,diet FROM timing WHERE id=?",
                                            (row["id"],)).fetchone(), (1, 1))

    def test_resumable_import(self):
        import index_vectors
        stored = {}
        writes = []

        def handle(request):
            path = request.url.path
            if request.method == "GET":
                result = {"points_count": len(stored), "config": {"params": {"vectors": {
                    "size": 128, "distance": "Dot", "datatype": "float16"}}}}
            elif path.endswith("/count"):
                result = {"count": len(stored)}
            elif request.method == "PUT":
                batch = json.loads(request.content)["batch"]
                self.assertEqual(set(batch), {"ids", "vectors"})
                stored.update(zip(batch["ids"], batch["vectors"], strict=True))
                writes.append(batch["ids"])
                result = {"status": "completed"}
            else:
                result = [{"id": i} for i in json.loads(request.content)["ids"] if i in stored]
            return httpx.Response(200, json={"result": result})

        def client(*args):
            return httpx.Client(base_url="https://example.test", transport=httpx.MockTransport(handle))

        with TemporaryDirectory() as tmp:
            source = Path(tmp)/"test.i8"
            source.write_bytes(bytes([255, 3])*128)
            with patch.multiple(index_vectors, SIZE=2, PACKED=source, connect=client, packed=lambda: True):
                for _ in range(2):
                    index_vectors.upload({"QDRANT_URL": "unused", "QDRANT_INDEX_KEY": "unused"})
            self.assertEqual(writes, [[1, 2]])
            self.assertEqual(stored[1][:2], [-1, 3])
