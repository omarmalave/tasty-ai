import csv
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from recipes import build, search
from profile_recipes import HEADER


class SearchTests(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "in.csv"
            out = path.with_suffix(".db")
            with path.open("w") as f:
                writer = csv.writer(f)
                writer.writerow(HEADER)
                for title in ["Italian soup", "Low Carb Italian Beef", "Tea", "Tea"]:
                    writer.writerow(["0", title, json.dumps(["rice"]), '["Cook 10 minutes"]', "", "test", "[]"])
            for _ in range(2):
                build(path, out, size=3, population=4)
                with sqlite3.connect(out) as db:
                    self.assertEqual(db.execute("select count(*) from recipes").fetchone()[0], 3)
                    hits = search(db, "beef", italian=True, low_carb=True)
                    self.assertEqual([r["id"] for r in hits], [2])
                    self.assertTrue(hits[0]["conflict"])
                    self.assertEqual(search(db, "beef", under=30), [])
                    self.assertEqual(search(db, "tea", low_carb=True), [])
