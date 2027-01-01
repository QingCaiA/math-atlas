import unittest
from types import SimpleNamespace
from unittest.mock import patch
import premise_effects as fx
import premise_audit as audit


class ProofArguments(unittest.TestCase):
    def setUp(self):
        self.scan = dict(declared=3, context=[dict(proof=True)], params=[
            dict(name='n', type='Nat', proof=False),
            dict(name='old', type='P n', proof=True),
            dict(name='new', type='Q n', proof=True),
        ])
        self.args = [dict(), dict(direct=0, uses=[[0, 'h']], refs=[]),
                     dict(direct=None, refs=['construct'])]
        self.notes = dict(old=dict(argument='h', kind='kept', reason='forwarded'),
                          new=dict(argument='construct n', kind='built', reason='derived',
                                   refs=['construct']))

    def test_forwarded_argument_cannot_count_as_built(self):
        slots = audit.proof_slots(self.scan, self.args, self.notes)
        self.assertEqual([x['name'] for x in slots['built']], ['new'])
        self.assertEqual([x['name'] for x in slots['kept']], ['old'])
        self.notes['old']['kind'] = 'built'
        with self.assertRaisesRegex(ValueError, '直接转交'):
            audit.proof_slots(self.scan, self.args, self.notes)

    def test_partial_application_and_dependency_mismatch(self):
        with self.assertRaisesRegex(ValueError, '部分应用'):
            audit.proof_slots(self.scan, self.args[:2], self.notes)
        self.notes['new']['refs'] = ['other']
        with self.assertRaisesRegex(ValueError, '缺指定依赖'):
            audit.proof_slots(self.scan, self.args, self.notes)

    def test_expanded_input_is_separate(self):
        self.scan['params'].append(dict(name='unused', type='R n', proof=True))
        self.args.append(dict(direct=None, refs=[]))
        self.notes['#4'] = dict(argument='proof', kind='expanded', reason='expanded')
        slots = audit.proof_slots(self.scan, self.args, self.notes)
        self.assertEqual([x['name'] for x in slots['expanded']], ['#4'])
        self.notes['#4']['kind'] = 'built'
        with self.assertRaisesRegex(ValueError, '展开输入'):
            audit.proof_slots(self.scan, self.args, self.notes)


class Evidence(unittest.TestCase):
    def setUp(self):
        self.p=dict(lean='make',binders='(x y : Nat) (H : Assumption x)')
        self.c=dict(lean='finish',binders='(v : Nat) (low : Lower v) (total : Sum v) (other : Constant)')
        names,inputs=fx.application(self.p,'obtain ⟨v,h,s⟩ := make a b H',True)
        _,args=fx.application(self.c,'obtain ⟨n,t⟩ := finish v h s K',False)
        self.pair=(dict(inputs=inputs,step='p',source='A',tool='make',method='M'),
                   dict(inputs=args,signature='finish (v : Nat)',step='c',site=dict(caller_hash='z'),tool='finish'),
                   dict(signature='target'),names)
        self.spec=dict(target='T',caller='target',provider=[2,2],consumer=[3,3],objects={'v':'v'},
            blocked='wrong table',parameters=['v'],cases=[],
            audit=dict(provider_parameters=['x','y'],supplied=dict(low='one',total='two'),retained=dict(other='K')))

    def build(self):
        with patch.object(fx,'endpoints',return_value=self.pair):
            return fx.build(None,SimpleNamespace(records={'T':dict(limits='scope')}),[],self.spec)

    def test_data_separation(self):
        r=self.build()
        self.assertEqual([p['name'] for p in r['discharged']],['low','total'])
        self.assertEqual([p['name'] for p in r['remaining']],['other'])
        self.assertEqual([p['name'] for p in r['audit']['requires']],['H'])
        self.assertEqual(fx.totals([r,r])['discharged'],2)
        self.spec['parameters']=[]
        with self.assertRaisesRegex(ValueError,'数据参数'):self.build()

    def test_cannot_credit_forwarded_assumptions(self):
        self.spec['audit']['supplied']['other']='forwarded'
        with self.assertRaisesRegex(ValueError,'逐项'):self.build()
        self.spec['audit']['supplied'].pop('other')
        self.spec['audit']['provider_parameters']=[]
        with self.assertRaisesRegex(ValueError,'数据参数'):self.build()

    def test_exact_and_shadowing(self):
        _,args=fx.application(self.c,'exact finish v h s K',False)
        self.assertEqual(len(fx.partition(['h','s'],args,['v'])[0]),2)
        self.pair[0]['inputs'][2]['argument']='h'
        with self.assertRaisesRegex(ValueError,'遮蔽'):self.build()

    def test_no_implicit_position_guess(self):
        with self.assertRaises(ValueError):
            fx.application(dict(lean='finish',binders='{x : Nat} (a : A x)'),'exact finish h',False)
        with self.assertRaises(ValueError):
            fx.application(dict(lean='finish',binders='(x x : Nat)'),'exact finish h k',False)
