import csv
import json
import tempfile
import unittest
from pathlib import Path

from profile_recipes import HEADER, evidence, run


def row(text, title="Italian low-carb dinner"):
    return ["0", title, '["egg"]', json.dumps([text]), "", "test", '["egg"]']


class TestProfile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "input.csv"
        self.out = self.path.with_suffix(".json")

    def scan(self, rows, batch=1):
        with self.path.open("w") as f:
            csv.writer(f).writerows([HEADER, *rows])
        return run(self.path, self.out, batch)

    def test_batches(self):
        good = row("Bake for 20 minutes")
        bad = good.copy()
        bad[2] = bad[3] = "["
        a, b = [self.scan([good, bad, good], size) for size in (1, 2)]
        self.assertEqual(a, b)
        self.assertEqual(a["rows"], dict(input=3, malformed=1, valid=2, distinct=1, redundant=1))
        self.assertEqual(a["coverage"]["unknown_total"], 1)
        self.assertEqual(a["coverage"]["unknown_yield"], 1)
        self.assertEqual(a["histograms"]["steps"], {1: 2})
        self.assertTrue(a["histograms"]["characters"])
        self.assertIsNone(a["tokens"])

    def test_joint(self):
        fast = row("Total time: 25 minutes")
        result = self.scan([fast, fast, row("Total 30 minutes"), row("Mix")])
        self.assertEqual(result["coverage"]["both"], 3)
        self.assertEqual(result["rates"]["joint"], 1/3)
        self.assertIsNone(self.scan([row("")])["rates"]["joint"])

    def test_evidence(self):
        flags = evidence("", "Italian seasoning", "Prep 5 minutes, cook 10 minutes, rest 5 minutes. Makes 12 cookies.")
        self.assertTrue({"prep","cook","rest","items","unknown_total","hint"} <= flags)
        self.assertFalse({"italian","servings","low_carb"} & flags)
        self.assertIn("conflict", evidence("Low-carb", "sugar", "Mix"))
        self.assertIn("ambiguous", evidence("", "", "Total 20 minutes. Total 40 minutes"))
        self.assertIn("servings", evidence("", "", "Serves 4"))
        self.assertNotIn("fast", evidence("", "", "Total 1 hour 15 minutes"))

    def test_incomplete(self):
        self.path.write_text(",".join(HEADER) + '\n"broken')
        with self.assertRaises(csv.Error):
            run(self.path, self.out, 1)
        self.assertFalse(json.loads(self.out.read_text())["complete"])

    def test_sample(self):
        from audit_sample import audit
        result = self.scan([row("Mix egg"), row("Mix egg!")])
        audit_result = audit(result["sample"])
        self.assertEqual(audit_result["near_count"], 1)
        self.assertEqual(audit_result["mentions"], dict(lines=2, directions=2, ner=2))
        self.assertEqual(audit_result["unique_entities"], 1)

    def test_missing(self):
        r = row("Mix")
        r[2], r[-1] = "null", ""
        result = self.scan([r])
        self.assertEqual(result["eligible"], 0)
        self.assertEqual(result["missing"]["NER:blank"], 1)
        self.assertEqual(result["missing"]["ingredients:missing_list"], 1)

    def test_wrong_digest(self):
        self.scan([row("Mix")])
        with self.assertRaises(ValueError):
            run(self.path, self.out, 1, "wrong")
        self.assertFalse(json.loads(self.out.read_text())["complete"])

    def test_total_scope(self):
        for phrase in ["Total flour 2 cups", "Total cooking time: 8 minutes", "Total calories 100"]:
            self.assertIn("unknown_total", evidence("", "", phrase))
        self.assertIn("ambiguous", evidence("", "", "Total time: 15 to 35 minutes"))

    def test_reservoir_and_distribution(self):
        rows = [row("Mix", str(i)) for i in range(5000)]
        a, b = (self.scan(rows, batch) for batch in (128, 1024))
        self.assertEqual(a, b)
        self.assertEqual(len({r[0] for r in a["sample"]}), 2000)
        for hist in a["histograms"].values():
            self.assertEqual(sum(hist.values()), len(rows))

    def test_source_protected(self):
        self.path.write_text("preserve me")
        with self.assertRaises(ValueError):
            run(self.path, self.path, 1)
        self.assertEqual(self.path.read_text(), "preserve me")

    def test_conflict_excluded(self):
        r = row("Total time: 12 minutes")
        r[2] = '["cauliflower rice"]'
        flags = self.scan([r])["coverage"]
        self.assertEqual(flags["conflict"], 1)
        self.assertEqual(flags["diet_hint"], 1)
        self.assertEqual(flags["joint"], 0)

    def test_reservoir_boundary(self):
        from unittest.mock import patch
        with patch("profile_recipes.random.Random.randrange", return_value=2000):
            result = self.scan([row("Mix", str(i)) for i in range(2001)], 1024)
        self.assertEqual(len(result["sample"]), 2000)
        self.assertEqual(result["sample"][-1][0], 2000)
