import unittest
from unittest.mock import Mock
from chat import respond


class Conversation(unittest.TestCase):
    def test_flow(self):
        find = Mock(return_value=[{"id": i, "conflict": False} for i in range(3)])
        turns = ["Cena italiana baja en carbohidratos"]
        self.assertEqual(len(respond(turns, find)["cards"]), 3)
        find.assert_called_with("", italian=True, low_carb=True, under=None)
        turns += ["¿Cuál tarda menos?", "Menos de media hora"]
        find.side_effect = lambda q, **kw: [] if kw["under"] else find.return_value
        self.assertFalse(respond(turns + ["la segunda"], find).get("recipe"))
        turns += ["Sin límite de tiempo", "la segunda"]
        self.assertEqual(respond(turns, find)["recipe"]["id"], 1)
        self.assertNotIn("recipe", respond(["la segunda"], find))
