import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from intent import lookup


class IntentTests(unittest.TestCase):
    def test_reservation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger"
            send = Mock(side_effect=TimeoutError)
            with self.assertRaises(TimeoutError):
                lookup("tomate", path, send, cap=1)
            with self.assertRaises(ValueError):
                lookup("tomate", path, send, cap=1)
            send.assert_called_once()

    def test_invalid_output(self):
        with tempfile.TemporaryDirectory() as directory:
            for terms in ([], ["a OR b"], ["tomato", 3], ["*"]):
                with self.assertRaises(ValueError):
                    lookup("tomate", Path(directory) / "ledger",
                           lambda _: (terms, 10, 0.0001))

    def test_localization(self):
        from intent import localize_recipe
        source = dict(id=5, title="Soup", ingredients=["1/2 cup water"], directions=["Boil 5 min."], link="private")
        valid = ["Sopa", "1/2 taza de agua", "Hervir 5 min."]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger"
            provider = Mock(return_value=(valid, 42, 0.001))
            result = localize_recipe(source, path, provider)
            self.assertNotIn("private", provider.call_args.args[0])
            self.assertEqual(result["recipe"]["directions"], valid[2:])
            self.assertEqual(result["recipe"]["id"], 5)
            with self.assertRaises(ValueError):
                lookup("tomate", path, provider, cap=1)
            for bad in (valid[:2], ["Sopa", "1 taza", valid[2]], ["", *valid[1:]],
                        [*valid[:2], "Hervir 50 min."]):
                with self.assertRaises(ValueError):
                    localize_recipe(source, path, lambda _: (bad, 1, 0))
