import unittest
from unittest.mock import Mock
from chat import respond


class Conversation(unittest.TestCase):
    def test_flow(self):
        find = Mock(return_value=[{"id": i, "conflict": False} for i in range(3)])
        turns = ["Cena italiana baja en carbohidratos"]
        self.assertEqual(len(respond(turns, find)["cards"]), 3)
        find.assert_called_with("", italian=True, low_carb=True, under=None, limit=3)
        turns += ["¿Cuál tarda menos?", "Menos de media hora"]
        find.side_effect = lambda q, **kw: [] if kw["under"] else find.return_value
        self.assertFalse(respond(turns + ["la segunda"], find).get("recipe"))
        turns += ["Sin límite de tiempo", "la segunda"]
        self.assertEqual(respond(turns, find)["recipe"]["id"], 1)
        self.assertNotIn("recipe", respond(["la segunda"], find))

    def test_combined_filters(self):
        def candidates(q, **kw):
            self.assertEqual(q, "chicken soup")
            self.assertTrue(kw["italian"])
            if kw["under"]:
                return []
            titles = ["Chicken pie", "Soup", "Soup 2", "Soup 3", "Soup 4"]
            return [{"id": i, "title": t, "conflict": i == 1}
                    for i, t in enumerate(titles[:kw["limit"]])]

        turns = ["Sopa italiana de pollo en menos de 30 minutos"]
        empty = respond(turns, candidates)
        self.assertTrue(empty["reset"])
        result = respond(turns + ["Sin límite de tiempo"], candidates)
        self.assertEqual([r["id"] for r in result["cards"]], [2, 3, 4])
        self.assertEqual([a["depth"] for a in result["trace"]], [3, 24])
