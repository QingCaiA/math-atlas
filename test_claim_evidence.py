"""Synthetic, offline tests. No local research records or production rebuilds."""
from contextlib import closing, nullcontext
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import atlas
import catalog
import claim_evidence
import register
import retrieve


class ClaimEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.db = self.folder/'sample.db'
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('create table studies(id primary key,doc text)')
        out = self.folder/'outputs'
        out.mkdir()
        self.paper = out/'paper.md'
        self.paper.write_text('标题\n分解见第一步\n参考文献 A\n\n', encoding='utf-8-sig')
        self.lean = out/'Main.lean'
        self.lean.write_text('namespace V\nlemma one : True := trivial\nend V\n',encoding='utf-8')
        self.evidence = [
            dict(kind='lean',source=str(self.lean),line=2),
            dict(kind='paper',source=str(self.paper),line=1,end_line=2),
            dict(kind='external',source=str(self.paper),line=3,ref='A')]
        self.claim = dict(id='q1',name='主结论',statement='模拟命题',scope='单个实例',
                          evidence=self.evidence,remaining='尚需外部结果')
        self.ref = dict(id='A',title='题录一',version='v2',locator='第 1 节',url='https://example.org/doc')
        self.raw = dict(id='A-UNIT',title='登记测试',summary='模拟',status='待核',limits='限本例',
                        verification='无',parent_basis='独立实例',sources=[str(self.paper)],
                        roots=[str(out)],main_claims=[self.claim],external_refs=[self.ref])
        for attr,obj in [('research',lambda:sqlite3.connect(self.db)),('lock',lambda name:nullcontext(True))]:
            p=patch.object(register,attr,obj)
            p.start()
            self.addCleanup(p.stop)

    def normalized(self, **extras):
        return register.normalize(deepcopy(dict(self.raw,**extras)))

    def snapshot(self, record, registering=None):
        # Use the real build and index while replacing only the input list, output and lock.
        with patch.object(catalog,'BASE',self.folder),patch.object(catalog,'TARGET',self.db), \
             patch.object(catalog,'compile_data',return_value=([deepcopy(record)],[],[],[])), \
             patch.object(catalog,'lock',lambda _:nullcontext(True)):
            catalog.build(registering)
        with closing(sqlite3.connect(self.db)) as db:
            return claim_evidence.trace(db,record['id'])

    def test_dry_and_snapshot(self):
        packet = self.folder/'input.json'
        packet.write_text(json.dumps(self.raw),'utf-8')
        with patch.object(register,'build',side_effect=AssertionError):
            self.assertEqual(register.register(packet,True),{'valid':'A-UNIT'})
        record = self.normalized()
        result = self.snapshot(record,'A-UNIT')
        evidence = result['main_claims'][0]['evidence']
        self.assertEqual(evidence[0]['sha'],hashlib.sha256(self.lean.read_bytes()).hexdigest())
        self.assertEqual(evidence[0]['declaration'],'V.one')
        self.assertEqual(evidence[1]['excerpt'],'标题\n分解见第一步')
        self.assertEqual(evidence[2]['anchor_state'],'located')
        self.assertEqual(result['external_refs'],[self.ref])
        self.lean.write_text('changed','utf8')
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(claim_evidence.trace(db,'A-UNIT','q1'),result)
            self.assertEqual(retrieve.find_studies(db,'模拟命题')[0]['id'],'A-UNIT')
            with self.assertRaises(ValueError):
                claim_evidence.trace(db,'A-UNIT','other')
        with self.assertRaisesRegex(ValueError,'证据变更'):
            self.snapshot(record,'A-UNIT')
        stale=self.snapshot(record)['main_claims'][0]['evidence']
        self.assertEqual(stale[0]['anchor_state'],'stale')
        self.assertNotIn('excerpt',stale[0])
        self.assertEqual(stale[1]['anchor_state'],'located')
        self.lean.unlink()
        self.assertEqual(self.snapshot(record)['main_claims'][0]['evidence'][0]['anchor_state'],'missing')

    def test_cli_and_duplicate_files(self):
        (self.lean.parent/'A.lean').write_bytes(self.lean.read_bytes())
        result=self.snapshot(self.normalized(),'A-UNIT')
        row=result['main_claims'][0]['evidence'][0]
        self.assertTrue(row['source'].endswith('Main.lean'))
        with patch.object(atlas,'research',lambda:sqlite3.connect(self.db)):
            args=atlas.argparse.Namespace(command='trace',query='a-unit',target='q1',n=1)
            self.assertEqual(atlas.run(args),result)

    def test_snapshot_integrity_and_legacy(self):
        self.snapshot(self.normalized())
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('update blobs set encoded=?',(claim_evidence.zlib.compress(b'changed'),))
            with self.assertRaisesRegex(ValueError,'摘要'):
                claim_evidence.trace(db,'A-UNIT')
        legacy=dict(id='A-LEGACY',title='旧记录',main_claims=[dict(name='legacy',link='tag')],external_refs=['ref'])
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('insert into studies values(?,?)',('A-LEGACY',json.dumps(legacy)))
            result=claim_evidence.trace(db,'A-LEGACY')
            self.assertEqual(result['main_claims'],[])
            self.assertIn('query reviewpack --id A-LEGACY',result['notice'])
            self.assertEqual(result['external_refs'],['ref'])

    def test_legacy_links_read_archive_only_and_reject_ambiguity(self):
        self.paper.write_text('标题\n[one](Main.lean#L2) [`V.one`](./Main.lean)\n'
                              '[one](../Main.lean) [one](https://example.org/Main.lean)\n'
                              '[one](%2F%2Fshare/Main.lean) [one](missing.lean)\n'
                              '[one](Another.lean) [missing](Main.lean)\n', encoding='utf8')
        (self.paper.parent/'Another.lean').write_text(
            'namespace P\nlemma one : True := trivial\nend P\nnamespace Q\nlemma one : True := trivial\nend Q','utf8')
        record = self.normalized()
        record.pop('main_claims')
        result = self.snapshot(record)
        rows=result['candidates']
        self.assertEqual(result['main_claims'],[])
        self.assertEqual([(r['line'],r['label'],r['declaration'],r['target_line']) for r in rows],
                         [(2,'one','V.one',2),(2,'V.one','V.one',2)])
        self.assertEqual(rows[0]['source_sha'],hashlib.sha256(self.paper.read_bytes()).hexdigest())
        self.assertEqual(rows[0]['sha'],hashlib.sha256(self.lean.read_bytes()).hexdigest())
        self.paper.unlink()
        self.lean.unlink()
        with closing(sqlite3.connect(self.db.as_uri()+'?mode=ro',uri=True)) as db:
            self.assertEqual(claim_evidence.trace(db,'A-UNIT'),result)
            self.assertEqual(db.total_changes,0)

    def test_bad_fields(self):
        for bad in [dict(main_claims='x'),dict(main_claims=[self.claim]*2),dict(external_refs=[]),
                    dict(external_refs=[self.ref]*2),dict(external_refs=[dict(self.ref,url='file:///doc')]),
                    dict(external_refs=[dict(self.ref,url='https://secret@example.org')]),
                    dict(main_claims=[dict(self.claim,id='')]),dict(main_claims=[dict(self.claim,scope=[]) ]),
                    dict(main_claims=[dict(self.claim,evidence=[])]),dict(main_claims=[dict(self.claim,approved=True)])]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                self.normalized(**bad)

    def test_bad_anchors(self):
        other=self.paper.parent/'other.md'
        other.write_text('unregistered','utf8')
        for bad in [dict(line=True),dict(line=0),dict(line=8),dict(line=1),dict(end_line=1),
                    dict(end_line=5),dict(sha='a'*64),dict(code_hash='a'*64),dict(declaration='one'),
                    dict(kind='finite'),dict(kind='bad'),dict(source='//offline/lost'),
                    dict(kind='paper',source=str(other),line=1),dict(kind='paper',source=str(self.paper),line=4),
                    dict(source=str(self.paper)),dict(anchor_state='located'),dict(ref='A')]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                e=dict(self.evidence[0],**bad)
                self.normalized(main_claims=[dict(self.claim,evidence=[e])])


if __name__=='__main__':
    unittest.main()
