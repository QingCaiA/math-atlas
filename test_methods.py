"""Offline. Synthetic registration is always dry or bound to a private temporary database."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing, nullcontext
from pathlib import Path
from unittest.mock import patch
import hashlib
import lean_index
import method_view as mv
import register
from base import BASE
from catalog import research


class Registration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        out = root/'outputs'
        out.mkdir()
        self.doc = out/'example.md'
        self.doc.write_text('模拟材料\n证明中使用引理 A。','utf8')
        self.lean = out/'Main.lean'
        self.lean.write_text('namespace Sample\ntheorem yes : True := trivial\nend Sample','utf8')
        self.db = root/'sample.db'
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute('create table studies(id primary key)')
        self.packet = root/'fixture.json'
        self.ref = dict(sha=hashlib.sha256(self.doc.read_bytes()).hexdigest(),line=2,match='使用引理')
        self.entry = dict(sha=hashlib.sha256(self.lean.read_bytes()).hexdigest(),line=2,lean='Sample.yes')
        self.method = dict(id='M-A-UNIT-X',source='A-UNIT',title='模拟方法',version='1',theorem='Sample.yes',
                           inputs='模拟输入',requires=['前提'],quantifiers='每个',output='输出',limits='边界',
                           evidence=[self.ref,self.entry])
        self.card = dict(id='A-UNIT',title='模拟',summary='模拟',limits='限测试',verification='无',status='候选',
                         parent_basis='测试',sources=[str(self.doc)],roots=[str(out)])

    def dry(self, **extras):
        self.packet.write_text(json.dumps(dict(self.card,**extras)),'utf8')
        with patch.object(register,'research',lambda:sqlite3.connect(self.db)), \
             patch.object(register,'lock',lambda name:nullcontext(True)), \
             patch.object(register,'build',side_effect=AssertionError('unexpected build')):
            return register.register(self.packet,True)

    def test_old_format_unchanged(self):
        self.assertEqual(self.dry(),{'valid':'A-UNIT'})

    def test_valid_lean_and_document(self):
        self.assertEqual(self.dry(methods=[self.method]),{'valid':'A-UNIT'})

    def test_wrong_source_lean_line_or_digest(self):
        for field in (dict(line=1),dict(line=True),dict(sha='a'*64),dict(lean='Sample.no'),dict(line=-1)):
            with self.assertRaises(ValueError):
                self.dry(methods=[dict(self.method,evidence=[dict(self.entry,**field)])])
        with self.assertRaises(ValueError):
            self.dry(methods=[dict(self.method,source='R16')])
        with self.assertRaises(ValueError):
            self.dry(methods=[self.method,self.method])

    def test_no_hidden_fields_or_raw_holdout(self):
        demo=dict(split='family',tested=2,passed=1,protocol_sha='b'*64)
        self.dry(methods=[dict(self.method,holdout=demo)])
        for extra in (dict(holdout=dict(demo,answers=['hidden'])),dict(holdout=dict(demo,passed=3)),
                      dict(evidence=[dict(self.ref,path='trial/answers')]),dict(trial='leak'),dict(requires=[])):
            with self.assertRaises(ValueError):
                self.dry(methods=[dict(self.method,**extra)])

    def test_applications_require_local_evidence(self):
        app = dict(method='M-OTHER-X',version='1',target='A-UNIT',kind='proof',why='模拟',missing=[],evidence=[self.ref])
        self.dry(method_uses=[app])
        self.dry(method_uses=[dict(app,kind='external',independence='模拟依据',evidence=[self.ref,self.entry])])
        for changed in (dict(target='OTHER'),dict(missing=['尚缺']),dict(evidence=[self.entry]),dict(kind='theorem'),
                        dict(kind='external')):
            with self.assertRaises(ValueError):
                self.dry(method_uses=[dict(app,**changed)])

    def test_change_between_validation_and_build(self):
        body = dict(self.card,methods=[self.method])
        mv.check_registration(body,[self.doc,self.lean],lean_index.scan)
        with closing(sqlite3.connect(':memory:')) as conn:
            conn.executescript('create table files(study,path,digest); create table blobs(digest,encoded);')
            with self.assertRaisesRegex(ValueError,'缺失'):
                mv.validate_archived(conn,body)

    def test_step_is_in_named_proof(self):
        text = ('namespace Sample\ntheorem yes : True := trivial\n'
                'theorem consumer (t : True := yes) : True := by\n'
                '  -- exact yes\n  /- yes -/\n  have yesLong := t\n'
                '  let _ := "yes"\n  exact yes\n'
                'theorem another : True := yes\nend Sample')
        self.lean.write_text(text,'utf8')
        step = dict(at=0,tool='Sample.yes',caller='Sample.consumer',
                    inputs='输入',result='结果',role='用途')
        anchor = dict(sha=hashlib.sha256(self.lean.read_bytes()).hexdigest(),line=8,match='yes')
        app = dict(method='M-OTHER-X',version='1',target='A-UNIT',kind='proof',why='模拟',
                   missing=[],evidence=[anchor],steps=[step])
        self.assertEqual(self.dry(method_uses=[app]),{'valid':'A-UNIT'})
        for i in range(2,10):
            if i!=8:
                with self.assertRaises(ValueError):
                    self.dry(method_uses=[dict(app,evidence=[dict(anchor,line=i)])])
        for bad in (dict(at=True),dict(at=-1),dict(at=1),dict(note='extra'),
                    dict(caller='Sample.another'),dict(tool='Sample.no'),dict(role='')):
            with self.assertRaises(ValueError):
                self.dry(method_uses=[dict(app,steps=[dict(step,**bad)])])
        for bad in (dict(steps=[]),dict(steps=[step,step]),dict(kind='name',missing=['no'])):
            with self.assertRaises(ValueError):
                self.dry(method_uses=[dict(app,**bad)])

    def test_single_line_and_nested_comments(self):
        body = ('theorem ok : True := /- x /- yes -/ -/ yes\n'
                'theorem other : True := by\n  exact yes')
        step = dict(tool='Demo.yes',caller='ok')
        self.assertEqual(mv.call_site(body,dict(line=1,match='yes'),step)['caller_line'],1)
        with self.assertRaises(ValueError):
            mv.call_site(body,dict(line=1,match='x'),step)
        with self.assertRaises(ValueError):
            mv.call_site(body,dict(line=3,match='yes'),step)
