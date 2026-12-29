"""Bounded backward search over AND/OR rules. No code or remote reads in data."""
from pathlib import Path
from itertools import product
import hashlib,json,re
ROOT=Path(__file__).resolve().parent/'data'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def solve(c,known=(),withdraw=()):
 """Each rule is a sufficient route under its own local hypotheses. Reject circular branches."""
 facts=(set(c['given'])|set(known))-set(withdraw)
 blocked=c['blocked']
 rules=c['rules']
 def paths(a,trail):
  if a in blocked:return [({a},set(),set())]
  if a in facts:return [(set(),set(),set())]
  if a in trail:return []
  opts=[i for i,b in enumerate(rules) if b['out']==a]
  if not opts:return [(set(),{a},set())]
  rows=[]
  for i in opts:
   parts=[paths(b,trail|{a}) for b in rules[i]['needs']]
   for comb in product(*parts):
    b,m,u=[set().union(*(v[k] for v in comb)) for k in range(3)]
    rows.append((b,m,u|{i}))
    if len(rows)>4096:raise ValueError('组合过多，请拆分问题')
  return rows
 hits=paths(c['goal'],set())
 hits.sort(key=lambda v:(len(v[0]),len(v[1]),len(v[2]),sorted(v[2])))
 out=[]
 for b,m,u in hits:
  if any(b==set(o['blocked']) and set(o['missing'])<m for o in out):continue
  out.append(dict(blocked={x:blocked[x] for x in sorted(b)},missing=sorted(m),steps=[rules[i] for i in sorted(u)]))
 return out
def query(q='',compact=False,control=None,root=ROOT):
 cfg=json.loads((root/'proofpaths.json').read_bytes())
 if sha(root/'index.json')!=cfg['index'] or sha(root/'routes.json')!=cfg['routes']:raise ValueError('索引或规则有变更，须重核引用。')
 catalog={x['id']:x for x in json.loads((root/'index.json').read_bytes())['cards']}
 cases=json.loads((root/'routes.json').read_bytes())
 q=q.strip().casefold();results=[]
 for c in cases:
  if q and q not in (c['id'].casefold(),c['study'].casefold(),c['origin'].casefold()) and q not in c['title'].casefold():continue
  for step in c['rules']:
   src=step['source']
   if src.startswith('L/') or re.fullmatch(r'\d+\.\d+/.*',src):
    if src not in catalog:raise ValueError('未找到引用 '+src)
    step.update(url=catalog[src]['url'],level=catalog[src]['status'],text=catalog[src]['body'] if src.startswith('L/') else catalog[src]['title'],scope=catalog[src]['scope'])
  args=control or {}
  if not isinstance(args,dict) or set(args)-{'known','withdraw'}:raise ValueError('仅接受 known 和 withdraw 条件数组')
  if any(not isinstance(v,list) or not all(isinstance(t,str) and len(t)<=200 for t in v) for v in args.values()):raise ValueError('条件必须为短文本数组')
  if set(args.get('known',[]))&set(args.get('withdraw',[])):raise ValueError('不能同时添加和撤回同一条件')
  if args:
   allowed={a for st in c['rules'] for a in st['needs']}|set(c['given'])
   if any(t not in allowed or t in c['blocked'] for v in args.values() for t in v):raise ValueError('条件须精确匹配本题的未阻断前提')
  routes=solve(c,**args)
  if not routes:raise ValueError('缺少无环路径')
  if __package__:
   from .proof_match import explain
  else:
   from proof_match import explain
  supplied=(set(c['given'])|set(args.get('known',[])))-set(args.get('withdraw',[]))
  routes=[explain(p,[c['goal']],supplied) for p in routes]
  best=routes[0]
  status='前提冲突' if best['blocked'] else '仍有缺口' if best['missing'] else '条件推演，未验收'
  x=dict(id=c['id'],study=c['study'],title=c['title'],goal=c['goal'],origin=c['origin'],status=status,guard=c['guard'],missing=best['missing'],blocked=best['blocked'],paths=len(routes),theorem=None)
  x.update(satisfied=best['satisfied'],derived=best['derived'],alternatives_blocked=sum(bool(p['blocked']) for p in routes))
  if not compact:x.update(given=sorted(supplied),routes=routes,control=args)
  results.append(x)
 return dict(total=len(results),results=results,index=cfg['index'][:12],rules=cfg['routes'][:12],notice='仅对已编码的条件找路径。缺口是该路线所需前提。示例仅作符号推演，不生成证明。')
def hint(q):
 try:
  page=query(q,True)
  return [dict(id=x['id'],status=x['status'],target=x['title'],missing=x['missing']) for x in page['results']]
 except (OSError,KeyError,ValueError,TypeError):return []
