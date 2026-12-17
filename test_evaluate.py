import unittest
from unittest.mock import patch

from chat import eligible_dish
from evaluate import controls
from verify_retries import check


class Evaluation(unittest.TestCase):
    def test_bounds(self):
        check()

    def test_context(self):
        for title in ("Soup Dip", "Bread Soup Bowls", "Chops With Mushroom Soup"):
            hit = dict(conflict=False, title=title)
            self.assertFalse(eligible_dish(hit, "soup"))
            self.assertTrue(eligible_dish(hit, "bread"))

    def test_false_positive_fails(self):
        with patch("evaluate.metered", return_value=(["111"], {})):
            with self.assertRaises(ValueError):
                controls()
