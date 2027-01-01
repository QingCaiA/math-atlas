import hashlib
import json
import sqlite3
import tempfile
import unittest
import zlib
from pathlib import Path

from candidate_review import FILE, Review, digest, matches_mode, conflict


class Triage(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/FILE
        db=self.db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""create table studies(id,doc);
            create table ideas(id,doc);create table edges(src,dst,kind,doc);
            create table files(study,path,digest);create table blobs(digest,encoded);""")
        self.row=dict(id='I-A',study='A-DEMO',source='old.md',line=1,question='Example 的有限集合计数结果能否达到 20？')
        db.execute("insert into ideas values(?,?)",('I-A',json.dumps(self.row)))
        for k,file in [('A-DEMO','old.md'),('A-SAMPLE-X','pass.md'),('A-SAMPLE-Y','new.md'),('A-SAMPLE-Z','fix.md')]:
            doc=dict(id=k,title=k,sources=[file],summary='Example 的有限集合计数结果有更强下界 25' if k.endswith('Y') else '',
                     status='记录',verification='核对原文',limits='同一目标')
            db.execute("insert into studies values(?,?)",(k,json.dumps(doc)))
            data=(file+'\n证据行').encode()
            sha=hashlib.sha256(data).hexdigest()
            db.execute("insert into files values(?,?,?)",(k,file,sha))
            db.execute("insert into blobs values(?,?)",(sha,zlib.compress(data)))
        db.executemany("insert into edges values(?,?,?,'{}')",[
            ('A-DEMO','A-SAMPLE-X','研究承接'),('A-SAMPLE-X','A-SAMPLE-Y','定理演化'),
            ('A-SAMPLE-Y','A-DEMO','定理演化'),('A-DEMO','A-SAMPLE-Z','调度')])
        self.spec=dict(id='I-A',state='refuted',successor='A-SAMPLE-Y',line=2,end=2,
                       reason='下界严格更强',remaining='精确阶仍未知')

    def write(self,state='refuted'):
        pool=Review(self.db,self.path)
        spec=dict(self.spec,state=state)
        entries=[dict(id='I-A',since=8,snapshot='f'*64,spec=spec,binding=pool.bind(self.row,spec),
                  known_revisions=[],path=['A-SAMPLE-X','A-SAMPLE-Y'])]
        self.path.write_text(json.dumps(dict(format=1,entries=entries,digest=digest(entries))),encoding='utf8')

    def test_path_is_not_proof(self):
        r=Review(self.db,self.path)
        self.assertEqual(r.paths('A-DEMO'),{'A-SAMPLE-X':['A-SAMPLE-X'],'A-SAMPLE-Y':['A-SAMPLE-X','A-SAMPLE-Y']})
        f=r.assess(self.row)
        self.assertEqual(f['state'],'suspect')
        self.assertFalse(f['stale'])
        with self.assertRaises(ValueError):r.bind(self.row,dict(self.spec,successor='A-SAMPLE-Z'))
        with self.assertRaises(ValueError):r.bind(self.row,dict(self.spec,end=4))
        self.assertTrue(conflict('有限集合','无限集合'))

    def test_outcome_and_history(self):
        self.write()
        self.assertNotIn('evidence',Review(self.db,self.path,rev=7).assess(self.row))
        x=Review(self.db,self.path,rev=8).project([dict(self.row,id='MA:I-A')])[0]
        self.assertTrue(matches_mode(x,'stale'))
        self.assertFalse(matches_mode(x,'active'))
        self.assertEqual(x['freshness']['evidence']['quote'],'证据行')
        self.assertEqual(x['check_successors'][0],'A-SAMPLE-Y')

    def test_narrowed_not_closed(self):
        self.write('narrowed')
        x=Review(self.db,self.path).project([self.row])[0]
        self.assertTrue(matches_mode(x,'narrowed'))
        self.assertFalse(matches_mode(x,'stale'))
        self.assertTrue(x['freshness']['remaining'])

    def test_changed_question_or_evidence(self):
        self.write()
        self.assertFalse(Review(self.db,self.path).assess(dict(self.row,question='其他'))['stale'])
        self.assertFalse(Review(self.db,self.path,active={'A-DEMO','A-SAMPLE-Y'}).assess(self.row)['stale'])
        self.db.execute("update blobs set encoded=?",(zlib.compress(b'other'),))
        self.assertEqual(Review(self.db,self.path).assess(self.row)['state'],'review')

    def test_revision_and_corruption(self):
        self.write()
        self.db.execute("insert into edges values('A-SAMPLE-Y','A-SAMPLE-Z','研究承接',?)",
                        (json.dumps({'relation':'证据更正'}),))
        result=Review(self.db,self.path).assess(self.row)
        self.assertFalse(result['stale'])
        self.assertIn('暂停',result['reason'])
        self.path.write_text('[]')
        self.assertEqual(Review(self.db,self.path).assess(self.row)['state'],'review')
