import sqlite3
import unittest
from unittest.mock import Mock

from chat import respond
from recipes import reported_minutes, search


class SourceTimes(unittest.TestCase):
    def test_metadata(self):
        for steps, expected in [
            (["Hands On: 10 minutes", "Total: 1 hour 30 minutes", "Bake."], 90),
            (["Work Time: 10 minutesTotal Time: 18 min", "Cook."], 18),
            (["Cook.", "Preparation:", "10 minutes. Total time:", "20 minutes."], 20),
            (["Pop.", "Total time 10 minutes"], 10),
            (["Mix.", "Total time: 2 hours 5 minutes"], 125),
        ]:
            self.assertEqual(reported_minutes(steps), expected)

    def test_reject(self):
        for steps in [
            [], ["Bake for 20 minutes"], ["Bake.", "Total cooking time: 10 minutes"],
            ["Cook.", "Total time 15 to 30 minutes"], ["Total time: 18 min", "Total time: 42 min"],
            ["Cook.", "Total time 0 minutes"], ["Mix.", "Total time 12 minutes excluding rest"],
            ["Hands On: 45 minutes", "Total: 20 minutes"], ["Total time: 5 minutes", "Chill overnight."],
        ]:
            self.assertIsNone(reported_minutes(steps), steps)

    def test_comparisons(self):
        for a, b, phrase in [(20,10,"segunda"), (10,20,"primera"), (10,10,"empatan"), (10,None,"10 min")]:
            find = Mock(return_value=[dict(total_minutes=m, conflict=False) for m in (a,b)])
            answer = respond(["Cena", "¿Cuál tarda menos?"], find)["text"]
            self.assertIn(phrase, answer)
            if b is None:
                self.assertNotIn("rápida", answer)

    def test_strict_limit_with_existing_filter(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE recipes(id, italian, low_carb, conflict, total_minutes, ingredients, directions, ner)")
        db.executemany("INSERT INTO recipes VALUES (?, ?, 0, 0, ?, '[]', '[]', '[]')",
                       [(1, 1, None), (2, 1, 30), (3, 0, 10), (4, 1, 29)])
        self.assertEqual([r["id"] for r in search(db, italian=True, under=30)], [4])
        self.assertEqual([r["id"] for r in search(db, italian=True, under=31)], [2, 4])

    def test_comparison_keeps_rank_without_new_search(self):
        rows = [dict(id=i, total_minutes=m, conflict=False) for i, m in enumerate((20, 10, 18))]
        find = Mock(return_value=rows)
        spans = []
        result = respond(["Under 30 minutes", "Which is faster?"], find, spans)
        self.assertEqual(result["cards"], rows)
        self.assertIn("second", result["text"])
        self.assertTrue(all(span["replay"] for span in spans))
        find.assert_called_once()
