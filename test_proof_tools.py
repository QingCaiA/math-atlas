"""Offline projection tests. All writes go to in-memory databases."""
from contextlib import closing
from pathlib import Path
from unittest import TestCase,skipUnless
import hashlib,json,sqlite3,zlib
import catalog,lean_index,method_view as mv,proof_tools as pt
from base import BASE

class Synthetic(TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        catalog.schema(self.db)
        self.k='A-TEST'
        self.doc=dict(id=self.k,title='模拟试验',sources=['report.md'],limits='限模拟',verification='未验',
                      summary='模拟',status='候选')
        self.file('report.md','引理。\n若给定 Local.relay 的前提，则可推出 True。')
        self.digest=self.file('Main.lean','namespace Local\nprivate theorem hide : True := trivial\n'
             'theorem relay (P : Prop) (h : P) : P := by\n  exact h\n'
             'theorem draft : True := by sorry\nend Local')
        self.db.execute('insert into studies values(?,?)',(self.k,json.dumps(self.doc)))
        self.book=mv.Book(self.db,BASE/'testing-not-used.json')
    def file(self,p,body):
        sha=hashlib.sha256(body.encode()).hexdigest()
        self.db.execute('insert into files values(?,?,?,?)',(self.k,p,'lean' if p.endswith('.lean') else 'document',sha))
        self.db.execute('insert into blobs values(?,?,?)',(sha,len(body.encode()),zlib.compress(body.encode())))
        if p.endswith('.lean'):
            for i,kind,n,q,s,h,_,_ in lean_index.scan(body):
                self.db.execute('insert into decls values(NULL,?,?,?,?,?,?,?,?,?)',(self.k,p,i,kind,n,q,s,h,0))
        return sha
    def page(self,**kw):
        return pt.Tools(self.db,None,self.book).page(self.db,**kw)

    def test_old_and_new_without_registration_fields(self):
        old=self.page()['results'][0]
        self.assertEqual(old['kind'],'auto')
        self.assertEqual(old['origin'],'on_read')
        self.assertEqual(old['entry']['lean'],'Local.relay')
        self.assertIn('h : P',old['entry']['binders'])
        self.assertEqual(old['entry']['result'],'P')
        self.assertIn('exact h',old['entry']['proof'])
        self.assertFalse(old['additional_entries'])
        self.assertTrue(pt.cache_record(self.db,self.doc))
        new=self.page()['results'][0]
        self.assertEqual(new['origin'],'snapshot')
        self.assertEqual(old['entry'],new['entry'])
        self.assertEqual(self.page(mode='proof')['total'],0)
        self.assertEqual(self.page(mode='lean',query='hide')['total'],0)
        self.assertEqual(self.page(mode='lean',query='draft')['results'][0]['entry']['risks'],['sorry'])

    def test_old_schema_and_paper(self):
        self.db.execute('drop table proof_tool_picks')
        self.db.execute('delete from decls')
        r=self.page()['results'][0]
        self.assertEqual(r['kind'],'auto')
        self.assertNotIn('entry',r)
        self.assertEqual(r['passage']['line'],2)
        self.assertEqual(r['inputs'],'给定 Local.relay 的前提')
        self.assertEqual(r['output'],'可推出 True')

    def test_file_change_and_invalidation(self):
        self.assertTrue(pt.cache_record(self.db,self.doc))
        self.db.execute("update blobs set encoded=? where digest=?",(zlib.compress(b'other'),self.digest))
        out=self.page()
        self.assertEqual(out['results'][0]['kind'],'stale')
        self.assertTrue(out['warnings'])

    def test_isolation(self):
        self.book.records[self.k]['title']='冻结评测 · 隐藏题'
        out=self.page()
        self.assertEqual(out['results'][0]['kind'],'design')
        self.assertNotIn('Local.relay',json.dumps(out))
        self.assertEqual(self.page(mode='lean')['total'],0)

    def test_type_split(self):
        sig='theorem test (f : (n : Nat) → n=n) {x : Nat} : ∀ i, i=x → True'
        self.assertEqual(pt.statement(sig,'test')[1],'∀ i, i=x → True')
        self.assertEqual(pt.statement('lemma demo : A → B','demo'),('','A → B'))

    def test_pages(self):
        for kw in [dict(mode='bad'),dict(offset=-1),dict(mode='linked'),dict(limit=201)]:
            with self.assertRaises(ValueError):self.page(**kw)
        self.assertEqual(self.page(limit=0)['total'],1)
        self.assertFalse(self.page(offset=1)['results'])
