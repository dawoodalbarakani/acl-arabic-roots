import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server

class WebApiTests(unittest.TestCase):
    def test_stats_match_database(self):
        with server.connect() as db:
            result = server.stats(db)
        self.assertEqual(result['roots'], 7051)
        self.assertEqual(result['sources'], 10)
        self.assertEqual(result['references'], 17661)
        self.assertEqual(result['verified_references'], 0)

    def test_search_and_pagination(self):
        with server.connect() as db:
            result = server.root_list(db, {'q':['أبب'], 'limit':['1'], 'offset':['0']})
        self.assertGreaterEqual(result['total'], 1)
        self.assertEqual(len(result['items']), 1)
        self.assertEqual(result['items'][0]['canonical'], 'أبب')

    def test_filters_are_parameterized(self):
        with server.connect() as db:
            result = server.root_list(db, {'q':["%' OR 1=1 --"], 'limit':['1000']})
        self.assertEqual(result['total'], 0)
        self.assertLessEqual(result['limit'], server.LIMIT_MAX)

    def test_detail_includes_source_records(self):
        with server.connect() as db:
            item = db.execute('SELECT id FROM roots ORDER BY id LIMIT 1').fetchone()
            result = server.root_detail(db, item['id'])
        self.assertIsNotNone(result)
        self.assertGreaterEqual(len(result['references']), 1)

    def test_database_is_read_only(self):
        with server.connect() as db:
            with self.assertRaises(Exception):
                db.execute("UPDATE roots SET editorial_note='tamper' WHERE id=1")

if __name__ == '__main__':
    unittest.main()
