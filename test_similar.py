import unittest
from unittest.mock import Mock

from chat import respond


class Alternatives(unittest.TestCase):
    def test_reference(self):
        find = Mock(side_effect=[[dict(id=i, conflict=False) for i in ids]
                                 for ids in ([1, 2, 3], [6, 7, 8])])
        r = respond(["Italian chicken", "second", "Similar recipes", "first"], find)
        self.assertEqual(r["recipe"]["id"], 6)
        find.assert_called_with("chicken", italian=True, low_carb=False, under=None, limit=3, seed=2)

    def test_no_selection(self):
        find = Mock()
        self.assertNotIn("cards", respond(["Recetas similares"], find))
        find.assert_not_called()

    def test_filtered_ranking(self):
        import sqlite3
        from unittest.mock import patch
        from recipes import search
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE recipes(id, italian, low_carb, conflict, total_minutes, ingredients, directions, ner)")
            db.executemany("INSERT INTO recipes VALUES (?,?,?,?,?,'[]','[]','[]')",
                           [(1,1,1,0,25), (2,1,1,0,None), (3,1,0,0,10), (4,1,1,0,20)])
            with patch("semantic.neighbors", return_value=[3,2,4,1]):
                hits = search(db, seed=10, low_carb=True, under=30)
                self.assertEqual([h["id"] for h in hits], [4,1])
