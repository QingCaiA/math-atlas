"""Synthetic checks for the opt-in CLI view. No local archive required."""
from copy import deepcopy
import unittest
from compact_view import page_view


class Compact(unittest.TestCase):
    def test_tool_evidence_and_limits(self):
        site = dict(caller_line=8, file='T.lean', line=11, match='apply main', sha='h', quote='text')
        step = dict(tool='main', caller='map', relation='study', role='reduce', inputs='x',
                    result='y', site=site, source_ref=dict(file='M.lean', line=5, sha='h'))
        row = dict(study='R', kind='auto', inputs='P', output='Q', guard='G', scope='S',
                   reported_status='unverified', steps=[step], followups=[dict(revision=True)],
                   checked_entries=[], additional_entries=[dict(lean='extra', risks=['marker'])],
                   entry=dict(lean='main', signature='P → Q', risks=[], proof='not needed',
                              binders='P', result='Q', file='M.lean', line=5))
        page = dict(total=4, offset=1, warnings=['stale'], results=[row,dict(kind='design'),dict(kind='stale')])
        before = deepcopy(page)
        view = page_view('tools',page)
        self.assertEqual(page,before)
        for k in ('total','offset','warnings'):
            self.assertEqual(view[k],page[k])
        self.assertEqual(view['results'][1:],page['results'][1:])
        r = view['results'][0]
        for k in ('inputs','output','guard','scope','kind','followups','reported_status','additional_entries'):
            self.assertEqual(r[k],row[k])
        self.assertEqual(r['entry']['signature'],'P → Q')
        self.assertNotIn('proof',r['entry'])
        self.assertEqual(r['steps'][0]['relation'],'study')
        self.assertEqual(r['steps'][0]['site']['line'],11)
        self.assertEqual(r['steps'][0]['source_ref']['file'],'M.lean')

    def test_case_boundary_and_uses(self):
        case = dict(id='C', statement='P', scope='finite', witness='long')
        other = dict(case,scope='infinite')
        guard = dict(cases=[case],alerts=['no'],conflicts=['changed'],revisions=['new'])
        row = dict(id='M',uses=[dict(kind='blocked',missing=['x']),dict(kind='internal')],
                   matched_uses=[1],cases=[case,other,case],quantifiers='all',requires=['x'],
                   transfer=dict(status='obstruction',missing=['x']))
        view=page_view('methods',dict(preflight=guard,results=[row]))
        self.assertEqual(view['preflight']['alerts'],['no'])
        self.assertEqual(view['preflight']['cases'][0]['scope'],'finite')
        r=view['results'][0]
        for k in ('transfer','uses','matched_uses','quantifiers','requires'):
            self.assertEqual(r[k],row[k])
        self.assertEqual(r['cases'][0],dict(case_ref='C'))
        self.assertEqual(r['cases'][1]['scope'],'infinite')
        self.assertEqual(r['cases'][2]['scope'],'finite')

    def test_discovery_and_checks(self):
        stage=dict(remaining=['p','p'],signature='∀ n, P → Q',limits='local',line=7,binders=['n'])
        row=dict(steps=[stage],proof=False,status='blocked',definition_checks=['check'],check_separately=['x'])
        src=dict(results=[row])
        view=page_view('discover',src)['results'][0]
        for k in ('proof','status','definition_checks','check_separately'):
            self.assertEqual(row[k],view[k])
        self.assertEqual(view['steps'][0]['remaining'],['p','p'])
        self.assertEqual(page_view('checks',src),src)

    def test_question_and_revision(self):
        q=dict(id='Q',question='?',stop='stop',status='candidate',quote='long',successors=['s'])
        rev=dict(id='B',via='A',summary='updated')
        recent=dict(studies=[dict(id='A',revisions=[rev],summary='old',limits='S',relations=[1])],
                    revisions=[rev],gaps=[q,dict(q,status='changed')])
        x=page_view('questions',dict(recent=recent,agenda_preview=[q],results=[]))
        self.assertEqual(x['recent']['revisions'],[rev])
        self.assertEqual(x['recent']['studies'][0]['revisions'],[dict(id='B',via='A')])
        self.assertEqual(x['agenda_preview'][0]['stop'],'stop')
        self.assertEqual(x['recent']['gaps'][0],dict(agenda_ref='Q'))
        self.assertEqual(x['recent']['gaps'][1]['status'],'changed')
