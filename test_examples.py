from pathlib import Path
import json
import unittest

from mathmodules_bridge import search
from mm_lemmas import synthesize
from mm_template import match
from proofpaths import ROOT


def sample(name):
    return json.loads((ROOT.parent / 'examples' / (name + '.json')).read_bytes())


class Examples(unittest.TestCase):
    def test_finite(self):
        p=sample('finite')
        self.assertEqual(synthesize(p)['candidates'][0]['missing'],['finite A'])
        p['given'].append('finite A')
        self.assertTrue(synthesize(p)['candidates'][0]['complete'])

    def test_joint(self):
        p=sample('joint')
        self.assertTrue(synthesize(p)['witness_conflict'])
        p['given'].append('round a')
        out=synthesize(p)
        self.assertFalse(out['witness_conflict'])
        self.assertEqual(out['joint_bindings'],[{'x':'a'}])

    def test_linear(self):
        p=sample('linear')
        self.assertIn({'terms':{'a':1,'b':1,'c':-1},'equals':0},synthesize(p)['candidates'])
        p['hold'].append([1,2,4])
        self.assertFalse(synthesize(p)['candidates'])

    def test_input_limits(self):
        p=sample('finite')
        for change in [dict(types={'A':'Type','f':'Endo.B'}),dict(context=''),dict(blocked={'inj A f':'反例'}),dict(given=['fake x'])]:
            with self.assertRaises(ValueError):
                synthesize(dict(p,**change))

    def test_guard(self):
        p=dict(mode='guards',context='两列布尔值',names=['p','q'],conclusion='q',train=[[1,1],[0,0]])
        self.assertEqual(synthesize(p)['candidates'][0]['needs'],['p'])
        self.assertFalse(synthesize(dict(p,hold=[[1,0]]))['candidates'])

    def test_all_extensions(self):
        cards=search(mode='method',limit=30)['results']
        self.assertEqual(len(cards),9)
        for card in cards:
            p=card['demo']
            self.assertEqual(synthesize(p)['candidates'][0]['missing'],card['requires'][-1:])
            self.assertTrue(synthesize(dict(p,given=card['requires']))['candidates'][0]['complete'])

    def test_template(self):
        p=sample('finite')
        goals=match({'goal':p['goals'][0],'given':p['given']})
        self.assertEqual(goals['paths'][0]['missing'],['finite A'])

    def test_discover(self):
        p=sample('finite')
        p.pop('context')
        p.pop('mode')
        p['given'].append('small A')
        result=synthesize(dict(mode='discover',context='测试布尔样本',logic=p,
            observations=dict(atoms=['small A','finite A'],train=[[1,1],[0,0]])))
        self.assertEqual(result['candidates'][0]['bridge']['out'],'finite A')
