import unittest
from unittest.mock import Mock

from chat import respond


class MemoryTests(unittest.TestCase):
    def test_reuse(self):
        find = Mock(return_value=[])
        reply = respond(["Italian low-carb dinner", "ingredients-es: salmon broccoli",
                         "Under 30 minutes"], find)
        saved = reply["preset"]
        self.assertEqual(saved, "preset:en:1:1:30:broccoli salmon")
        find.reset_mock()
        restored = respond([saved], find)
        self.assertEqual(restored["language"], "en")
        find.assert_called_once_with("broccoli salmon", italian=True, low_carb=True, under=30, limit=3)
        self.assertEqual(respond([saved, "Remove time limit"], find)["preset"],
                         "preset:en:1:1:0:broccoli salmon")

    def test_invalid(self):
        find = Mock(return_value=[])
        for invalid in ("preset:en:0:1:1500:chicken", "preset:es:1:1:0:pollo!", "preset:es:1:0:0:" + "a" * 31):
            with self.assertRaises(ValueError):
                respond([invalid], find)
        find.assert_not_called()
        with self.assertRaises(ValueError):
            respond(["Pollo", "preset:es:1:0:0:soup"], find)

    def test_no_partial_state(self):
        find = Mock(return_value=[])
        self.assertNotIn("preset", respond(["ingredients-es: rice pepper cheese salt tomato onion", "pollo"], find))
        self.assertNotIn("preset", respond(["Cena italiana", "sin gluten"], find))
