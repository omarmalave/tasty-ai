import unittest
from unittest.mock import Mock
from agents import run


class AgentTests(unittest.TestCase):
    def test_adaptive(self):
        find = Mock(return_value=[])
        model = Mock(side_effect=[["es","search","italian","low","chicken","~roasted"],
                                  ["retry","baked"], ["retry"], ["stop"]])
        result = run(["Tengo pollo"], find, model)
        self.assertEqual([c.args[0] for c in find.call_args_list],
                         ["chicken roasted", "baked chicken", "chicken"])
        for call in find.call_args_list:
            self.assertTrue(call.kwargs["italian"] and call.kwargs["low_carb"])
        self.assertEqual(result["history"], ["preset:es:1:1:0:chicken"])

    def test_limit(self):
        find = Mock(return_value=[dict(id=1, title="Chicken soup", conflict=False)])
        model = Mock(side_effect=[["en","search","soup"], ["retry","green"],
                                  ["retry","hot"], ["accept"]])
        r = run(["preset:en:1:0:30:chicken", "Soup"], find, model)
        self.assertEqual(r["history"], ["preset:en:1:0:30:chicken hot soup"])
        self.assertEqual(model.call_count, 4)

    def test_reference(self):
        find = Mock(return_value=[dict(id=1, conflict=False,title="A"),dict(id=2,conflict=False,title="B")])
        r = run(["preset:es:1:1:0:", "¿Tienes algo más rápido?"], find, Mock(return_value=["es","faster"]))
        self.assertIn("No puedo determinar",r["text"])
        self.assertIn("30",r["text"])
        r = run(r["history"]+["Me quedo con la segunda"],find,Mock(return_value=["es","second"]))
        self.assertEqual(r["recipe"]["id"],2)

    def test_time_refinement(self):
        model = Mock(side_effect=[["es","faster"], ["retry","quick"]])
        r = run(["preset:es:1:1:0:", "Tengo menos de media hora"], Mock(return_value=[]), model)
        self.assertEqual(r["history"], ["preset:es:1:1:30:"])
        self.assertTrue(r["reset"])
        cleared = run(r["history"] + ["Sin límite de tiempo"], Mock(return_value=[]),
                      Mock(return_value=["es","reset"]))
        self.assertEqual(cleared["history"], ["preset:es:1:1:0:"])

    def test_provider_failure(self):
        result = run(["Italian dinner"], Mock(return_value=[]), Mock(side_effect=TimeoutError))
        self.assertTrue(result["degraded"])
        self.assertEqual(result["language"], "en")

    def test_exclusion(self):
        model = Mock()
        result = run(["Cena sin huevo"], Mock(), model)
        self.assertNotIn("cards", result)
        model.assert_not_called()

    def test_bounded_decisions(self):
        from itertools import product
        options = [["accept"], ["stop"], ["retry"], ["retry","hot"], ["retry","cold"]]
        for decisions in product(options, repeat=3):
            find = Mock(return_value=[dict(id=1, title="Chicken", conflict=False)])
            model = Mock(side_effect=[["en","search","chicken","italian","low","30"], *decisions])
            result = run(["Italian low carb chicken under 30 minutes"], find, model)
            queries = [call.args[0] for call in find.call_args_list]
            self.assertLessEqual(len(queries), 3)
            self.assertEqual(len(queries), len(set(queries)))
            self.assertEqual(model.call_count, len(queries) + 1)
            for call in find.call_args_list:
                self.assertIn("chicken", call.args[0].split())
                self.assertEqual(call.kwargs, dict(italian=True, low_carb=True, under=30, limit=3))
            self.assertEqual("cards" in result, decisions[len(queries)-1] == ["accept"])

    def test_lower_carb_followup(self):
        model = Mock(side_effect=[["en", "clarify"], ["stop"]])
        result = run(["preset:en:1:0:0:chicken", "Do you have an option with less carbs?"],
                     Mock(return_value=[]), model)
        self.assertEqual(result["history"], ["preset:en:1:1:0:chicken"])

    def test_dish_survives_focus_change(self):
        model = Mock(side_effect=[["es","search","italian","~crispy"], ["retry","crispy","Italian soup"], ["accept"]])
        find = Mock(side_effect=[[], [dict(id=1, title="Italian Soup", conflict=False)]])
        result = run(["Busco una sopa italiana, idealmente con un toque crujiente"], find, model)
        self.assertEqual([c.args[0] for c in find.call_args_list], ["crispy soup", "soup"])
        self.assertEqual(result["history"], ["preset:es:1:0:0:soup"])
