import copy, json, unittest
from pathlib import Path
from audit import intake, estimate, reconcile
from report import build

class Checks(unittest.TestCase):
    def setUp(self):
        self.r=json.loads(Path('results.json').read_text())
    def test_frozen_inputs(self):
        self.assertEqual(intake({})['p'],self.r['p'])
    def test_boundary_and_weights(self):
        rows=[('A',1950,90,700),('A',1951,91,0),('A',1952,92,3),('B',1952,100,6)]
        self.assertEqual(estimate(rows,self.r['p'],'0000'),(3,3,2))
        self.assertEqual(estimate(rows,self.r['p'],'0010'),(3.75,3,2))
    def test_endpoints(self):
        self.assertEqual(self.r['cells']['0000']['years'],110)
        self.assertEqual(self.r['cells']['1111']['years'],71)
        self.assertEqual(len(self.r['cells']),9)
        self.assertEqual(len(self.r['sensitivity']['leave_out']),10)
        self.assertTrue(reconcile(self.r)['verified'])
    def test_drop_run(self):
        del self.r['cells']['1100']
        with self.assertRaises(ValueError): reconcile(self.r)
    def test_disagreement(self):
        self.r['crosscheck']['1111']+=0.01
        with self.assertRaises(ValueError): reconcile(self.r)
    def test_block_failed_cell(self):
        self.r['cells']['1110']['editor_match']=False
        with self.assertRaises(ValueError): build(self.r)
    def test_missing_lens(self):
        self.r['p']['lenses'].remove('Bitcoin')
        with self.assertRaises(ValueError): build(self.r)
    def test_page(self):
        html=build(self.r)
        for term in ('/Users/', 'file://', '.private/', 'localhost', '<script'):
            self.assertNotIn(term,html)
        self.assertEqual(Path('index.html').read_text(),html)
        for ref in ('protocol.json','results.json','README.md'):
            self.assertTrue(Path(ref).is_file())
