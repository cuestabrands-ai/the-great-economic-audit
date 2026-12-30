import json, unittest
from pathlib import Path
from monetary import protocol,gold,money,checked
from reviewers import admissible,score

class MonetaryChecks(unittest.TestCase):
    def setUp(self):
        self.p=protocol()
        self.r=json.loads(Path('audits/results.json').read_text())
    def test_reextract(self):
        actual=money({'plan':self.p})['money']
        self.assertEqual(actual['n'],110)
        self.assertTrue(actual['within_chart_tolerance'])
        for k in ('pearson','spearman','without_top5'):
            self.assertAlmostEqual(actual[k],self.r['money'][k],places=6)
        self.assertAlmostEqual(actual['pearson'],.95043,places=5)
    def test_groups(self):
        g=gold({'plan':self.p})['gold']
        self.assertEqual(g,self.r['gold'])
        self.assertEqual((g['within_bound'],g['within_half']),(14,13))
        self.assertLess(g['gaps'][3],0)
        self.assertAlmostEqual(sum(g['gaps'][2:6]),g['cumulative_gap'])
        self.assertAlmostEqual(g['cumulative_gap'],29.24,places=2)
    def test_input_change(self):
        with self.assertRaises(ValueError):
            checked(Path('audits/gold.csv'),self.p['002'])
    def test_review_filter(self):
        self.assertFalse(score('A or B','A'))
        self.assertFalse(admissible('Bitcoin','How did Bitcoin change industrial output?'))
        self.assertTrue(admissible('Bitcoin','How could modern data test Bitcoin purchasing power?'))
        self.assertTrue(admissible('Data quality','Could measurement error in M2 affect the estimate?'))
        self.assertFalse(admissible('Data quality','Did measurement error bias growth in 2040?'))
    def test_scores(self):
        cases=json.loads(Path('audits/review-scores.json').read_text())
        for entry in cases.values():
            self.assertEqual(len(entry['items']),10)
            self.assertEqual(entry['correct'],sum(v['correct'] for v in entry['items']))
            for r in entry['items']:
                self.assertEqual(r['correct'],sum(a==b for a,b in zip(r['answers'],'AB',strict=True)))
                if r['eligible']:
                    self.assertEqual(r['correct'],2)
    def test_perspectives(self):
        for n in ('002','003'):
            body=Path('audits/'+n+'.md').read_text()
            for role in self.p['review']['roles'][2:]:
                self.assertIn('| '+role+' |',body)
