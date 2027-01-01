"""Read-only candidate triage. Use only the selected archive and active lineage.
Kept identical in MathAtlas and AgentAtlas. A heuristic cannot close a question.
"""
import json
import re
from collections import defaultdict, deque

if __package__:
    from .method_view import check, digest, string, SHA
    from .proof_tools import read_lines, ERRORS
else:
    from method_view import check, digest, string, SHA
    from proof_tools import read_lines, ERRORS

FILE = 'candidate-reviews-v1.json'
LABELS = dict(solved='已解决', refuted='被否定', narrowed='范围缩小',
              suspect='疑似过期', review='后继待核', current='未见后继')
CLOSED = {'solved','refuted'}
REVISION = re.compile('修订|纠正|更正|订正|勘误|撤回|撤销|取代|替代旧|漏报')
OUTCOME = re.compile('已解决|已排除|不可能|反驳|排除|精确|下界|上界|必要|只剩|取等|当且仅当|反例|缩至|缩到|不再要求|全覆盖|最小值|最大值|同时达到|等价于')
IGNORE = set('能否 是否 尚未 未定 解决 一般 未证 未解 证明 取值 结论 给出 成立 仍未 已经 存在 可能 任意 充分 问题 条件 完整 全部 后续'.split())


def tokens(text):
    parts = re.findall(r'[A-Za-z][\w.]*|[0-9]+(?:[./][0-9]+)*|[\u3400-\u9fff]+',
                       re.sub(r'(?<=[a-zA-Z])(?=[\u3400-\u9fff])',' ',text),re.ASCII)
    return {w for p in parts for w in ([p] if p.isascii() and len(p)>1 else
            [p[i:i+2] for i in range(len(p)-1)])} - IGNORE


def topics(s):
    return set(re.findall(r'(?<![A-Za-z0-9])R\d{1,3}(?!\d)',s))


def conflict(prompt,text):
    # A mismatch is a reason to suppress a text hint, never a proof of distinctness.
    return bool(re.search('有限集|集合有限', prompt) and re.search('无限集|集合无限', text))


def key(row):
    return row['id'].removeprefix('MA:')


def load(path):
    if not path.exists():
        return []
    pack = json.loads(path.read_bytes())
    items = pack['entries']
    check(pack['format']==1 and isinstance(items,list) and pack['digest']==digest(items),'候选复核包校验失败')
    for item in items:
        check(string(item['id']) and type(item['since']) is int and item['since']>0
              and SHA.fullmatch(item['snapshot']) and isinstance(item['spec'],dict),'候选复核版本无效')
    return items


def matches_mode(row,mode):
    state = row.get('freshness',{}).get('state')
    return (not mode or mode=='all' or state==mode or
            mode=='stale' and state in CLOSED or
            mode=='active' and state in ('current','narrowed'))


def describe(f):
    loc = f.get('evidence')
    return ' · '.join(s for s in (f['label'],f.get('successor'),f.get('reason'),
        ('仍需核对 '+f['remaining']) if f.get('remaining') else '',
        (loc['file']+' L'+str(loc['line'])+'–'+str(loc['end'])) if loc else '') if s)


class Review:
    def __init__(self,db,path,edges=None,active=None,rev=None):
        self.db = db
        self.records = {k:json.loads(s) for k,s in db.execute('select id,doc from studies')
                        if active is None or k in active}
        self.graph = defaultdict(set)
        self.corrections = defaultdict(set)
        self.cache = {}
        if edges is None:
            edges = (dict(src=u,dst=v,kind=k,reason=json.loads(d).get('relation',''))
                     for u,v,k,d in db.execute("select src,dst,kind,doc from edges where kind in ('定理演化','研究承接')"))
        for e in edges:
            u,v = e['src'],e['dst']
            if u==v or u not in self.records or v not in self.records or e['kind'] not in ('定理演化','研究承接'):
                continue
            self.graph[u].add(v)
            rec = self.records[v]
            if e.get('revision') or REVISION.search(rec['title']+rec['status']+e.get('reason','')):
                self.corrections[u].add(v)
        self.features = {}
        for k,v in self.records.items():
            text = v['title']+' '+v['summary']
            self.features[k] = (text,tokens(text),OUTCOME.search(text))
        self.ideas = {k:json.loads(v) for k,v in db.execute('select id,doc from ideas')}
        self.entries = {}
        self.error = False
        try:
            for item in load(path):
                if rev is not None and rev < item['since']:
                    continue
                previous = self.entries.get(item['id'])
                check(item.get('replaces')==(digest(previous) if previous else None),'复核记录重叠')
                self.entries[item['id']] = item
        except ERRORS+(OSError,):
            self.entries.clear()
            self.error = True

    def paths(self,start):
        """Shortest paths, including indirect successors. Never follow scheduling links."""
        if start not in self.cache:
            paths = {start:[]}
            todo = deque([start])
            while todo:
                u = todo.popleft()
                for v in sorted(self.graph[u]):
                    if v not in paths:
                        paths[v] = paths[u]+[v]
                        todo.append(v)
            del paths[start]
            self.cache[start] = paths
        return self.cache[start]

    def bind(self,row,spec):
        check(set(spec)=={'id','state','successor','line','end','reason','remaining'},'请核对复核字段')
        qid,u,v = key(row),row['study'],spec['successor']
        check(qid==spec['id'] and v in self.paths(u),'须有同一候选及可见的实际后继')
        check(spec['state'] in ('solved','refuted','narrowed') and string(spec['reason'])
              and string(spec['remaining']),'填写范围、判断依据与余项，无余项请写明边界')
        original = self.ideas.get(qid)
        if original:
            check(original['study']==u and original['question']==row['question'],'原问题有变')
        else:
            check(qid.startswith('G-') and row['source'] in ('limits','summary')
                  and row['quote'] in self.records[u][row['source']],'无法核对原问题')
        start,end = spec['line'],spec['end']
        check(type(start) is int and type(end) is int and 0<start<=end<start+32,'后继原件行号无效')
        def file(study,path):
            sha = self.db.execute('select digest from files where study=? and path=?',(study,path)).fetchone()
            check(sha,'候选原件不可见')
            return sha[0]
        before,after = self.records[u],self.records[v]
        src = file(u,original['source'] if original else before['sources'][0])
        if original:
            _,body = read_lines(self.db,u,src)
            check(0<original.get('line',1)<=len(body),'原问题位置已变')
        sha = file(v,after['sources'][0])
        name,body = read_lines(self.db,v,sha)
        quote = '\n'.join(body[start-1:end]).strip()
        check(end<=len(body) and string(quote),'后继证据为空、过长或超出原文')
        evidence = dict(study=v,file=name,sha=sha,line=start,end=end,quote=quote)
        def signature(r):
            return [r[k] for k in ('id','title','summary','status','limits','verification')]
        return dict(pin=digest([signature(before),signature(after),src,original or
                    [qid,row['source'],row['quote'],row['question']]]),evidence=evidence)

    def assess(self,row):
        u = row['study']
        paths = self.paths(u)
        def mark(state,**data):
            return dict(state=state,label=LABELS[state],stale=state in CLOSED,**data)
        if self.error:
            return mark('review',reason='复核包校验失败，已停用历史判断')
        item = self.entries.get(key(row))
        if item:
            try:
                spec = item['spec']
                bound = self.bind(row,spec)
                v = spec['successor']
                check(item['binding']==bound,'记录变动')
                check(item['path'] and item['path'][-1]==v and all(k in paths for k in item['path']) and
                      all(b in self.graph[a] for a,b in zip([u]+item['path'],item['path'])),
                      '原路径失效')
                check(not (self.revisions(item['path']+[u])-set(item['known_revisions'])),'新修订')
                check(not row.get('claims') or spec['state']=='solved','解决主张须另核')
                return mark(spec['state'],reason=spec['reason'],remaining=spec['remaining'],
                            successor=v,evidence=bound['evidence'],path=item['path'],review=digest(item))
            except ERRORS:
                return mark('review',reason='原题、证据、路径或修订发生变化，暂停原判断',review=digest(item))
        if not paths:
            return mark('current')
        prompt = row['question']+' '+row.get('quote','')
        words = tokens(prompt)
        family = topics(u)
        hits = []
        for v,route in paths.items():
            text,terms,signal = self.features[v]
            if not signal or conflict(prompt,text):
                continue
            if len(route)>1 and family and not family.intersection(topics(v)):
                continue
            common = sorted(words & terms)
            anchors = [t for t in common if re.fullmatch(r'\d+[./]\d+|[A-Za-z]{3,}|\d{3,}',t)
                       and t not in ('mod','Lean')]
            # Several nearby words or a distinctive shared token warrant a look.
            # Even a strong overlap cannot establish matching quantifiers or close a row.
            if (len(common)>=6 or len(common)>=3 and anchors):
                hits.append((-len(common)-2*len(anchors),len(route),v,common))
        if hits:
            _,_,v,common = min(hits)
            return mark('suspect',successor=v,path=paths[v],
                        reason='需核对对象和量词 · '+self.records[v]['title'],overlap=common[:6])
        return mark('review',reason='后继不能单独证明覆盖')

    def revisions(self,nodes):
        return {k for u in nodes for k in self.corrections[u]}

    def project(self,rows):
        out = []
        for row in rows:
            f = self.assess(row)
            paths = self.paths(row['study'])
            follow = sorted(paths,key=lambda v:(v!=f.get('successor'),len(paths[v]),v))
            obj = dict(row,freshness=f,label=f['label'])
            if follow:
                obj.update(check_successors=follow[:4],follow_count=len(follow))
            out.append(obj)
        return sorted(out,key=lambda r:r['freshness']['stale'])
