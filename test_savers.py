import unittest,json,math
from pathlib import Path
from xml.etree import ElementTree
from savers import plan,households,debt,savers,ibond,count,pd
from verify_savers import verify006
import evidence_review as v2
import rotating as v3
from benchmark import sample
from evidence_report import gate,render

def load(name):return json.loads(Path(name+'.json').read_text())

class SaverChecks(unittest.TestCase):
    def test_second_implementation(self):
        self.assertEqual(verify006(),126)
    def test_interest_period(self):
        rates=plan()['006']['issue_rates']
        self.assertAlmostEqual(ibond(pd.Period('2022-10','M'),rates),1.0481*math.sqrt(1.0324))
        self.assertAlmostEqual(ibond(pd.Period('2022-11','M'),rates),1.03445*math.sqrt(1.01895))
        with self.assertRaises(ValueError):ibond(pd.Period('2024-05','M'),rates)
    def test_baskets(self):
        calculated=savers(plan()['006'])
        self.assertAlmostEqual(calculated['cash_after_35'],50.00276133592969)
        for basket,assets in calculated['baskets'].items():
            self.assertEqual(len(assets),6)
            for asset,row in assets.items():
                self.assertEqual(row['n'],32)
                expected=load('audits/006')['baskets'][basket][asset]
                for k in ['median','worst','loss']:self.assertAlmostEqual(row[k],expected[k])
                if asset in ['BTC','gold']:
                    self.assertLess(row['after_costs']['median'],row['median'])
    def test_shock(self):
        r=households(plan()['007'])
        self.assertEqual(r,load('audits/007'))
        self.assertEqual(r['matched'],18)
        self.assertLess(r['max_component_gap'],1e-10)
        for row in r['offsets']: self.assertAlmostEqual(row['from_parts'],row['net'])
        for row in r['groups']:
            if 'mirror' in row:
                self.assertLess(row['computed']*row['mirror'],0)
    def test_count(self):
        self.assertEqual(count('41.7',12),5)
        self.assertEqual(count('67',12),8)
        with self.assertRaises(ValueError):count('41.8',12)
    def test_reconcile(self):
        c=debt(plan()['008'])
        self.assertEqual(c,load('audits/008'))
        self.assertEqual([k for k,d in c['counts'].items() if d['sum']!=d['full']],['Japan'])
        self.assertEqual(c['counts']['Japan']['blocks'],[5,0,10])
        us=c['exploratory_US']
        self.assertAlmostEqual(us['initial_pct']*us['nominal_debt_multiple']/us['nominal_gdp_multiple'],us['final_pct'])
        for d in c['us'].values():
            self.assertEqual(sum(d[k]['negative'] for k in ['1945-1956','1957-1968','1969-1980']),d['1945-1980']['negative'])
    def test_charts_and_perspectives(self):
        for k in ['006','007','008']:
            ElementTree.parse('audits/'+k+'.svg')
            md=Path('audits/'+k+'.md').read_text()
            for phrase in ['Hard money','Austrian economics','Bitcoin']:self.assertIn(phrase,md)
class ReviewChecks(unittest.TestCase):
    def test_fresh_samples(self):
        batches=[list(fn()) for fn in (sample,v2.cohort,v3.fresh)]
        self.assertEqual(len({r[0] for batch in batches for r in batch}),288)
        for batch in batches:
            for label in v3.labels:
                for domain in v3.files:self.assertEqual(sum(r[1:3]==(domain,label) for r in batch),16)
    def test_rotations(self):
        for i,order in enumerate(v3.layouts):
            for j,label in enumerate(order):
                decoded=v3.normalize('ABCD'[j],i)
                if label=='unknown':self.assertEqual(decoded,'?')
                else:self.assertEqual(v3.orders[i]['ABC'.index(decoded)],label)
        self.assertTrue(all(a!=b for a,b in zip(*v3.layouts)))
    def test_no_answers(self):
        for fn in [v2.prompt,v3.question]:
            msg=fn(('treatment','outcome','excerpt'),v3.orders[0])
            self.assertNotIn('paper_id',msg)
            self.assertIn('excerpt',msg)
    def test_abstain(self):
        scores=v2.evaluate()
        self.assertEqual(scores,load('validation/v2/results'))
        self.assertIsNone(scores['all']['accuracy'])
        self.assertFalse(scores['meets_screen'])
    def test_recompute(self):
        self.assertEqual(v3.evaluate(),load('validation/v3/results'))
        self.assertEqual(gate(),load('validation/v3/decision'))
        self.assertFalse(gate()['autonomous_publication'])
        self.assertEqual(render(),Path('validation/evidence.md').read_text())
