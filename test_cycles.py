from collections import Counter
from pathlib import Path
from xml.etree import ElementTree
import json,re,unittest
from cycles import inputs,housing,deflation,assets,blocks,estimate
from check_cycles import verify
from cycle_review import challenges,roles
from cycle_validation import read,decision,render,reasons
import referee as v

def audit(k):
    return json.loads(Path('audits/'+k+'.json').read_text())

class CycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.j,cls.frame=inputs()
    def test_different_implementation(self):
        self.assertEqual(verify(self.j,self.frame),(1470,138,[[299,19],[85,20]]))
    def test_housing(self):
        result=housing(self.j)
        for k,d in result.items():
            ref=audit('009')[k]
            self.assertEqual(d['n'],ref['n'])
            for group in ['rate','lending']:
                for y,r in d[group].items():
                    for key in ['beta','se']:
                        self.assertAlmostEqual(r[key],ref[group][y][key])
                    if k=='main':self.assertAlmostEqual(r['beta'],r['dummy_ols'])
    def test_output(self):
        for k,d in deflation(self.j).items():
            ref=audit('010')[k]
            for g in ['below','other']:
                self.assertEqual(d[g]['n'],ref[g]['n'])
                self.assertEqual(d[g]['contractions'],ref[g]['contractions'])
            for y in ['output','risk']:
                self.assertAlmostEqual(d[y]['beta'],ref[y]['beta'])
                if k=='main':self.assertAlmostEqual(d[y]['beta'],d[y]['dummy_ols'])
    def test_blocks(self):
        d=blocks(self.j)
        self.assertFalse(((d.growth==0)|(d.inflation==0)).any())
        for i in range(5):
            s=blocks(self.j,i)
            self.assertTrue((s.year%5==i).all())
            self.assertTrue((s.year+5<=2019).all())
            for lo,hi in [(1914,1919),(1939,1947)]:
                self.assertFalse(((s.year<=hi)&(s.year+5>=lo)).any())
    def test_no_variation(self):
        s=blocks(self.j)
        s['constant']=1
        self.assertIsNone(estimate(s,'growth','constant'))
        self.assertIsNone(estimate(s[s.iso=='USA'],'growth','inflation'))
    def test_assets(self):
        for k,row in zip(['009','010'],assets(self.frame)):
            for name,d in row.items():
                for key,val in d.items():self.assertAlmostEqual(val,audit(k)['US'][name][key])
    def test_reports(self):
        for k in ['009','010']:
            ElementTree.parse('audits/'+k+'.svg')
            md=Path('audits/'+k+'.md').read_text()
            for role in roles[2:]:self.assertIn('**'+role+'.**',md)
            self.assertEqual(len(challenges()[k]),5)

class RefereeTests(unittest.TestCase):
    def test_no_reuse(self):
        old=list(v.sample())+list(v.cohort())+list(v.fresh())
        now=list(v.cases())
        keys={u for u,*_ in old+now}
        ids=[json.loads(l)['paper_id'] for domain in v.files
             for l in (v.source/f'tasks/task1_{domain}.jsonl').read_bytes().splitlines()
             if v.sha(l)[:20] in keys]
        self.assertEqual(len(set(ids)),504)
        for domain in v.files:
            self.assertEqual(Counter(k for _,d,k,_ in now if d==domain),{'+':48,'-':48,'None':12})
    def test_order(self):
        for uid in read('4B'):
            self.assertTrue(all(a!=b for a,b in zip(v.layout(uid,0),v.layout(uid,1))))
            for i in [0,1]:
                for c,key in zip('ABCD',v.layout(uid,i)):
                    y=v.normalize(uid,c,i)
                    self.assertEqual('unknown' if y=='?' else v.orders[i]['ABC'.index(y)],key)
            self.assertNotIn(uid,v.question(('x','y','body'),v.layout(uid,0)))
        with self.assertRaises(ValueError):v.normalize(uid,'Z',1)
    def test_retrieval(self):
        msg=v.retrieve({'treatment':'credit','outcome':'growth'},
                       'Background. The credit effect on growth is insignificant. Another sentence.')
        self.assertIn('insignificant',msg)
    def test_score_and_sources(self):
        r=v.evaluate()
        self.assertEqual(r,read('results'))
        self.assertEqual(sum(reasons().values()),216)
        d=decision(r)
        self.assertFalse(d['autonomous_publication'])
        self.assertEqual(d,read('decision'))
        self.assertEqual(render(r,d),Path('validation/v4/README.md').read_text())
        for p in map(Path,['README.md','audits/009.md','audits/010.md','audits/cycle-tables.md',
                           'validation/v4/README.md','audits/agenda.md','audits/cycle-plan.md']):
            for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
                if not link.startswith(('http','#')):
                    self.assertTrue((p.parent/link.split('#')[0]).exists(),link)
