import unittest
import json
from pathlib import Path
from compare import compare
class Example(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads(Path(__file__).with_name('trials.json').read_text('utf8'))
    def test_decode_rate_can_mislead(self):
        r=compare(self.rows)
        self.assertEqual(r['A'],dict(first_ms=400,tokens_per_s=32))
        self.assertEqual(r['B'],dict(first_ms=500,tokens_per_s=40))
        self.assertFalse(r['candidate_starts_sooner'])
    def test_improved_start(self):
        for t in self.rows:
            if t['arm']=='B':
                t['first_visible_ms']-=200
        self.assertTrue(compare(self.rows)['candidate_starts_sooner'])
    def test_unequal_arms(self):
        with self.assertRaises(ValueError): compare(self.rows[:-1])
    def test_withhold(self):
        for k,v in [('passed',False),('device','other'),('warm',False),('model_digest','other'),
                    ('eval_duration',0),('eval_count',True),('first_visible_ms',None),
                    ('first_visible_ms',float('nan')),('suite',''),('prompt','private')]:
            with self.subTest(field=k):
                with self.assertRaises(ValueError):
                    compare([dict(self.rows[0],**{k:v})]+self.rows[1:])
if __name__=='__main__':
    unittest.main()
