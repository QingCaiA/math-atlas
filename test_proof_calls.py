import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from proof_calls import calls,identity,matches
from method_view import call_site


class Projection(unittest.TestCase):
    def setUp(self):
        self.step=dict(tool='A.first',caller='B.last',source='R1',target='R2',method='M-X',
                  site=dict(sha='b',line=3,caller_line=2,caller_hash='h'),source_ref=dict(sha='a',line=1))
        self.book=SimpleNamespace(steps=[],revs=dict(R1=2,R2=3),
                        records={k:dict(title=k,status='仅用示例',limits='示例') for k in ('R1','R2')},
                        cards={})
        self.index=SimpleNamespace(book=self.book,issues=[],cards=dict(R1=dict(kind='proof'),
                                   R2=dict(kind='proof',pick=['b',2,'B.last','h'])))
    def test_latest_and_pending(self):
        self.index.cards['R1']=dict(kind='auto',title='旧')
        self.index.cards['R2']=dict(kind='auto',title='新')
        self.book.cards['m']=dict(id='M-X',version='1',source='R1',uses=[
            dict(kind='reported',target='R2',steps=[self.step])])
        rows=calls(None,self.index,{},'',True)['results']
        self.assertEqual([r['id'] for r in rows],['R2','R1'])
        self.assertEqual(len(rows[0]['items']),2)
        self.assertEqual(calls(None,self.index,{},'',False)['counts']['target_proofs'],0)
    def test_no_false_field(self):
        body='namespace B\ntheorem last : True := x.first\nend B'
        with self.assertRaises(ValueError):
            call_site(body,dict(line=2,match='x.first'),self.step)
        with self.assertRaises(ValueError):
            call_site(body,dict(line=2,match='x.first'),self.step,'wrong')
    @patch('proof_calls.locate',return_value=dict(code_hash='h',signature='True'))
    def test_dedup_and_stale(self,_):
        self.book.steps=[self.step,self.step,dict(self.step,site=dict(self.step['site'],line=5))]
        db=SimpleNamespace(execute=lambda *x:SimpleNamespace(fetchone=lambda:None))
        r=calls(db,self.index,{},'',False)
        self.assertEqual(r['counts']['target_proofs'],1)
        self.assertEqual(r['counts']['steps'],2)
        self.assertEqual(r['counts']['entry_body_check'],0)
        r=calls(db,self.index,dict(body_checks={identity(self.step):dict(caller_hash='wrong')}),'',False)
        self.assertEqual(r['counts']['steps'],1)
        self.assertTrue(r['warnings'])
    def test_related_tag_is_not_a_proof_endpoint(self):
        from method_view import Book
        self.assertFalse(Book.endpoint('R2','A-R3-SAMPLE'))
        self.assertTrue(Book.endpoint('R2','A-R1-R2-SAMPLE'))
        self.assertFalse(Book.endpoint('R1','A-R10-SAMPLE'))
    def test_filter(self):
        self.assertFalse(matches('R1','A-R10-T'))
        self.assertTrue(matches('R1','A-R1-T'))

if __name__=='__main__':unittest.main()
