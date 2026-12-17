import unittest

from recipe_tools import connect


class RecipeTools(unittest.TestCase):
    def test_protocol(self):
        with connect() as call:
            self.assertTrue(call(limit=25).isError)
            self.assertTrue(call(limit=-1).isError)
            self.assertTrue(call(query="x" * 301).isError)

    def test_real_filters(self):
        from recipes import INDEX, search
        import sqlite3
        from contextlib import closing
        if not INDEX.exists():
            self.skipTest("Build the private index for parity checks")
        with connect() as call, closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
            for filters in (dict(query="chicken", italian=True), dict(low_carb=True, under=30),
                            dict(italian=True, low_carb=True, seed=1105854)):
                response = call(**filters)
                self.assertFalse(response.isError)
                self.assertEqual(response.structuredContent["recipes"], search(db, **filters))
