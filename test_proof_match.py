import copy
import unittest
from proof_match import dispatch,brief


class Shared(unittest.TestCase):
    def setUp(self):
        self.p=dict(mode='joint',context='同一有限域，两个独立存在结论。',
                    types=dict(a='Perm',b='Perm'),slots=dict(x='Perm'),
                    goals=['sum ?x','product ?x'],given=['sum a','product b'])

    def trial(self,**kw):
        return dispatch(scope=dict(self.p,**kw))

    def test_distinct_witnesses(self):
        r=self.trial()
        self.assertTrue(r['witness_conflict'])
        self.assertFalse(r['joint_bindings'])
        self.assertTrue(all(x['missing'] for x in r['candidates']))

    def test_separate_goals(self):
        r=self.trial(slots=dict(x='Perm',y='Perm'),goals=['sum ?x','product ?y'])
        self.assertEqual(r['joint_bindings'],[dict(x='a',y='b')])

    def test_alias_transitivity(self):
        r=self.trial(slots=dict(x='Perm',y='Perm',z='Perm'),same=[['x','y'],['y','z']],
            goals=['sum ?x','product ?z','sum ?y'])
        self.assertTrue(r['witness_conflict'])

    def test_not_pairwise(self):
        r=self.trial(types=dict(a='Perm',b='Perm',c='Perm'),
            goals=['P ?x','Q ?x','R ?x'],given=['P a','P b','Q b','Q c','R a','R c'])
        self.assertTrue(r['witness_conflict'])
        self.assertFalse(r['joint_bindings'])

    def test_same_witness_in_prerequisites(self):
        r=self.trial(goals=['goal ?x'],rules=[dict(out='goal ?x',needs=['sum ?x','product ?x'])])
        self.assertFalse(r['joint_bindings'])
        self.assertTrue(all(not c['complete'] for c in r['candidates']))

    def test_alternatives(self):
        r=self.trial(blocked={'product a':'具体碰撞'},rules=[dict(out='sum b',needs=['extra b'])])
        self.assertEqual(r['candidates'][0]['missing'],['extra b'])
        self.assertEqual(r['candidates'][1]['blocked'],{'product a':'具体碰撞'})
        self.assertFalse(r['joint_bindings'])
        self.assertEqual(self.trial(given=['sum a','product a'])['joint_bindings'],[dict(x='a')])

    def test_type_and_bound(self):
        for patch in [dict(given=['sum ?x']),dict(blocked={'sum a':'矛盾'}),
            dict(goals=['sum ?x','sum ?y'],slots=dict(x='Perm',y='Rep'),same=[['x','y']]),
            dict(types={str(i):'Perm' for i in range(65)}),dict(goals=['unknown ?w'])]:
            with self.assertRaises(ValueError):self.trial(**patch)

    def test_backwards(self):
        p=dict(mode='joint',context='有限类型上的自映射',types={'R':'Type','f':'Endo.R'},
             goals=['done R f'],given=['finite R','endo R f','left_inverse R f'],
             rules=[dict(out='done R f',needs=['bij R f'])])
        c=dispatch(scope=p)['candidates'][0]
        self.assertEqual([s['out'] for s in c['steps']],['inj R f','bij R f','done R f'])
        self.assertTrue(c['complete'])
        self.assertIn('finite R',c['satisfied'])
        self.assertIn('bij R f',c['derived'])

    def test_cycle(self):
        r=self.trial(goals=['end ?x'],rules=[dict(out='end ?x',needs=['end ?x'])])
        self.assertEqual(len(r['cyclic']),2)
        self.assertFalse(r['joint_bindings'])

    def test_control(self):
        self.assertEqual(dispatch('finite')['results'][0]['missing'],['finite A'])
        row=dispatch('finite',{'known':['finite A']})['results'][0]
        self.assertFalse(row['missing'])
        self.assertIsNone(row['theorem'])
        with self.assertRaises(ValueError):
            dispatch('finite',{'known':['unknown']})

if __name__=='__main__': unittest.main()
