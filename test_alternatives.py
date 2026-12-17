import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from evaluate_alternatives import HEADER, audit, lexical, recall


class AlternativeEvidence(unittest.TestCase):
    def test_overlap_and_ties(self):
        pool = {4: {"egg"}, 3: {"egg"}, 2: {"egg"}, 1: {"egg", "rice"}, 5: {"fish"}}
        self.assertEqual(lexical(pool, 4), [2, 3, 1])

    def test_seed_excluded_from_denominator(self):
        self.assertEqual(recall([2, 4, 5], [1, 2, 3], 1), 0.5)
        for invalid in ([1, 2, 3], [2, 2, 3], [2, 3]):
            with self.assertRaises(ValueError):
                recall(invalid, [1, 2, 3], 1)

    def test_reject_missing_and_changed_rows(self):
        db = Mock()
        db.execute.return_value.fetchone.return_value = ("changed",)
        with TemporaryDirectory() as folder:
            source = Path(folder) / "source.csv"
            with source.open("w", newline="") as file:
                csv.writer(file).writerows([HEADER, ["0", "original"]])
            for i in (1, 2):
                with self.assertRaises(ValueError):
                    audit(db, {i}, source)
