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
