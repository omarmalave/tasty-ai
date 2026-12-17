import csv
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

import catalog
from agents import run
from recipes import INDEX, search


class CatalogTests(unittest.TestCase):
    def test_complete_build(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'example.csv'
            with source.open('w') as file:
                out = csv.writer(file)
                out.writerow(catalog.HEADER)
                for extra in ('rice vinegar', 'bonito', 'fish sauce', 'octopus', 'mentsuyu'):
                    out.writerow([0, 'Japanese cucumber salad', json.dumps(['cucumber', extra]),
                                  '["Toss together."]', 'example.org', 'test', '["cucumber"]'])
            index = source.with_suffix('.db')
            catalog.build(source, index, 5)
            with closing(sqlite3.connect(index)) as db:
                self.assertEqual(len(search(db, 'cucumber', limit=10)), 5)
                hits = search(db, 'japanese vegetarian', estimates=True, under=20)
                self.assertEqual([h['id'] for h in hits], [1])
                self.assertEqual(hits[0]['ingredients'], ['cucumber', 'rice vinegar'])
                self.assertTrue(hits[0]['estimated'])
                self.assertFalse(search(db, 'japanese vegetarian', estimates=True, under=5))

    def test_conversation(self):
        for text, bound in [('menos de 20 minutos', 20), ('hasta 45 minutos', 46)]:
            find = Mock(return_value=[dict(id=123, title='Tofu', conflict=False)])
            model = Mock(side_effect=[['es', 'search'], ['accept']])
            reply = run(['Cena japonesa vegetariana en ' + text], find, model)
            self.assertEqual(reply['history'], [f'preset:es:0:0:{bound}:japanese vegetarian'])
            model = Mock(side_effect=[['es', 'first']])
            selected = run(reply['history'] + ['La primera'], find, model)
            self.assertEqual(selected['recipe']['id'], 123)
            find.assert_called_with('japanese vegetarian', italian=False, low_carb=False, under=bound, limit=3)

    @unittest.skipUnless(INDEX.exists(), 'Private index required')
    def test_full_index(self):
        with closing(sqlite3.connect(INDEX)) as db:
            if db.execute('PRAGMA user_version').fetchone()[0] != 2:
                self.skipTest('Pilot index')
            self.assertEqual(db.execute('SELECT count(*) FROM recipes').fetchone()[0], 2231142)
            vegetarian = search(db, "vegetarian", estimates=True)
            self.assertRegex(vegetarian[0]["title"].lower(), r"omelette|curry|stew|burger|pizza|risotto|pasta|soup|enchiladas|tacos|noodles|lasagna|chili")
            for query, bound in [('japanese vegetarian', 20), ('mexican vegetarian', 30), ('greek', 25)]:
                hits = search(db, query, estimates=True, under=bound)
                self.assertTrue(hits, query)
                self.assertTrue(all(0 < hit['total_minutes'] < bound for hit in hits))
