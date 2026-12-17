import sqlite3
import unittest
from contextlib import closing
from unittest.mock import Mock, patch

from agents import run
from chat import present
from recipes import INDEX, search
from timing import estimate


class ReadyDinner(unittest.TestCase):
    def test_quantity_retry(self):
        from intent import localize_recipe
        source = dict(id=1, title="Soup", ingredients=["1/2 cup"], directions=["Mix"])
        usage = dict(tokens=15, usd=0.001, ms=3)
        with patch("intent.metered", side_effect=[(["Sopa", "2 tazas", "Mezclar"], usage.copy()),
                                                 (["[[Q]] taza"], usage)]) as calls:
            result = localize_recipe(source)
        self.assertEqual(calls.call_args.args[0], '["[[Q]] cup"]')
        self.assertEqual(result["recipe"]["ingredients"], ["1/2 taza"])
        self.assertEqual(result["tokens"], 30)

    def test_bound_and_preservation(self):
        for message, limit in [("Que no duren más de 30 minutos", 31), ("Tengo menos de media hora", 30),
                               ("No more than 30 minutes", 31), ("Under 30 minutes", 30)]:
            model = Mock(side_effect=[["es", "search", "salad", "shrimp", "pasta"], ["stop"]])
            result = run(["preset:es:1:1:0:", message], Mock(return_value=[]), model)
            self.assertEqual(result["history"], [f"preset:es:1:1:{limit}:"])
            model = Mock(side_effect=[["es", "search", "salmon"], ["stop"]])
            result = run(result["history"] + ["Con salmón"], Mock(return_value=[]), model)
            self.assertEqual(result["history"], [f"preset:es:1:1:{limit}:salmon"])

    def test_waits_and_heat(self):
        self.assertEqual(estimate("Tomato salad", ["tomato", "oil"], ["Toss together."]), 10)
        for step in ("Refrigerate overnight.", "Chill for one hour.", "Heat.", "Marinate.", "Wait 20 minutes."):
            self.assertIsNone(estimate("Salad", ["tomato", "oil"], ["Toss.", step]))

    def test_no_english_draft(self):
        reply = dict(language="es", recipe={"title":"English"})
        with patch("chat.localize_recipe", side_effect=ValueError("Missing quantity")):
            with self.assertRaises(ValueError):
                present(reply)

    @unittest.skipUnless(INDEX.exists(), "Requires pinned index")
    def test_index(self):
        with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
            for bound in (30, 31):
                hits = search(db, "chicken", under=bound, estimates=True, limit=24)
                self.assertEqual(any(h["total_minutes"] == 30 for h in hits), bound == 31)
                self.assertTrue(all(0 < h["total_minutes"] < bound for h in hits))
            hits = search(db, italian=True, low_carb=True, estimates=True, under=30)
            self.assertEqual(len({h["title"] for h in hits}), 3)
            self.assertTrue(all(h["estimated"] and h["total_minutes"] < 30 for h in hits))
            self.assertEqual(search(db, italian=True, low_carb=True, under=30), [])
