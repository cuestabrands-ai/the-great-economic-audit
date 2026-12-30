import json,unittest
from pathlib import Path
from xml.etree import ElementTree
from extensions import plan,purchasing,credit,source,fit,pd
from crosscheck import verify
from score_external import merge,decode,interval,metrics,evaluate
from release_check import decide,gate
from benchmark import sample,prompt,orders,engines
from audit_review import roles,cases

def load(k):return json.loads(Path(k+'.json').read_text())

class StudyTests(unittest.TestCase):
    def test_cash_and_gold(self):
        assets=load('audits/005')['planned']
        self.assertEqual(assets['USD']['rolling']['12']['loss'],109)
        self.assertEqual(assets['gold']['rolling']['60']['loss'],0)
        for v in assets.values():
            self.assertEqual(v['high']['n']+v['low']['n'],v['rolling']['12']['n'])
            for h,r in v['rolling'].items():self.assertEqual(r['n'],121-int(h))
    def test_005_rebuild(self):
        actual=purchasing(plan()['005'])
        expected=load('audits/005')
        for view,assets in actual.items():
            for name,v in assets.items():
                for h,s in v['rolling'].items():
                    for key,val in s.items():self.assertAlmostEqual(val,expected[view][name]['rolling'][h][key])
    def test_second_implementation(self):
        self.assertEqual(verify(),223)
    def test_credit_rebuild(self):
        c=credit(plan()['004'])
        self.assertEqual((c['main']['n'],c['crises']),(1712,63))
        self.assertEqual(sum(q['crises'] for q in c['quartiles']),63)
        self.assertEqual(len(c['leave_out']),18)
        self.assertGreater(min(c['leave_out'].values()),0)
        for key in ['main','unwind','build','old','rate','country_only','post1950','pre2007']:
            for field in ['n','beta','se','clusters']:
                self.assertAlmostEqual(c[key][field],load('audits/004')[key][field])
    def test_fixed_effects(self):
        rows=[(i,j,(i+2)*j,10*i-4*j+3*(i+2)*j) for i in range(5) for j in range(6)]
        d=pd.DataFrame(rows,columns=['iso','year','growth','crisisJST'])
        self.assertAlmostEqual(fit(d)['beta'],3)
    def test_figures(self):
        for k in ['004','005']:
            self.assertIsNotNone(ElementTree.parse('audits/'+k+'.svg').getroot())
            md=Path('audits/'+k+'.md').read_text()
            for role in roles[2:]:self.assertIn('| '+role+' |',md)
    def test_corruption(self):
        with self.assertRaises(ValueError):source('jst.dta','wrong')

class ReviewTests(unittest.TestCase):
    def test_external_set(self):
        cohort=list(sample())
        self.assertEqual(len(set(k for k,*_ in cohort)),96)
        for _,_,_,data in cohort:
            self.assertEqual(set(data),{'context','treatment','outcome'})
    def test_switch(self):
        self.assertEqual(decode(['A','C']),['+','+'])
        self.assertEqual(merge([['B','A'],['B','A']]),'-')
        self.assertEqual(merge([['B','B'],['B','A']]),'abstain')
        self.assertEqual(merge([['?','?'],['?','?']]),'abstain')
        with self.assertRaises(ValueError):merge([['A','C']])
    def test_zeros(self):
        self.assertIsNone(interval(0,0))
        v=metrics([('econ','None',{k:['?','?'] for k in engines},'abstain')])
        self.assertIsNone(v['accuracy'])
        self.assertEqual(v['correct_share'],0)
    def test_no_auto_release(self):
        good={k:{c:{r:['A','B'] for r in roles} for c in cases} for k in engines}
        self.assertFalse(decide({'meets_screen':True},good)['autonomous_publication'])
        good['4B']['004']['Bitcoin']=['A','A']
        self.assertEqual(decide({'meets_screen':False},good)['case_roles_for_review'],[['004','Bitcoin']])
    def test_recompute(self):
        self.assertEqual(evaluate(),load('validation/results'))
        self.assertEqual(gate(),load('validation/decision'))
