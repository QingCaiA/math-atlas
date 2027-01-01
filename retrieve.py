from catalog import *
import unicodedata
from privacy import short
SYN=[
 '单射 单射性 injective injection', '双射 bijective bijection', '满射 surjective surjection',
 '有限 finite finiteSet', '反例 counterexample', '等价 iff equivalence', '基数 cardinality',
 '上界 upperBound', '下界 lowerBound', '引理 lemma', '映射 map function'
]
def fold(s):return unicodedata.normalize('NFKC',str(s)).casefold().replace('–','-').replace('−','-')
def terms(q):
 s=fold(q)[:450]
 s=re.sub(r'第\s*(\d{1,3})\s*轮',lambda m:f' r{int(m[1]):02d} ',s)
 s=re.sub(r'(?<![a-z])r(\d)(?!\d)',r'r0\1',s)
 exact=re.findall(r'[af]-[a-z0-9-]+|(?<![a-z])r\d{2,3}(?!\d)|\d+/\d+|[a-z][a-z0-9_.-]+|[\u4e00-\u9fff]{2,}',s)
 exact=[a for a in exact if a not in ['查找','之前','继续','问题','定理','论文','之前的','的研究','最新','研究','找一下','哪些','现在','the','with','of','and','to']]
 syn=[];p=[]
 for group in SYN:
  g=fold(group).split()
  if any(w in s for w in g):
   p.extend(w for w in g if w in s);syn.extend(g)
 sub=[a[i:i+2] for a in exact if len(a)>=5 and '\u4e00'<=a[0]<='\u9fff' for i in range(len(a)-1)]
 return list(dict.fromkeys(p+exact))[:14],list(dict.fromkeys(syn))[:24],list(dict.fromkeys(sub))[:30]
def relevance(v,t):
 s=fold(v);a,b,z=t
 return sum(12+min(len(w),8) for w in a if w in s)+sum(4 for w in b if w in s)+sum(1 for w in z if w in s)
def choose(top,n):
 return [d for score,_,d in sorted(top,key=lambda x:(-x[0],x[1]))[:n] if score>0]
def find_studies(c,q,n=6):
 t=terms(q);items=[];ix=0
 for row in c.execute("select doc from studies"):
  r=json.loads(row[0]);sid=fold(r['id'])
  a=4*relevance(sid+' '+r['title']+' '+' '.join(r['tags']),t)+2*relevance(r['summary'],t)+relevance(r['limits'],t)
  if r.get('custom') and (r.get('main_claims') or r.get('external_refs')):
   fields=[v for claim in r.get('main_claims',[]) for v in
           (claim.get('id'),claim.get('name'),claim.get('statement'),claim.get('scope'),claim.get('remaining'),
            *(e.get('declaration') for e in claim.get('evidence',[])))]
   fields.extend(ref['title'] for ref in r.get('external_refs',[]) if isinstance(ref,dict))
   a+=relevance(' '.join(v for v in fields if v),t)
  if sid in t[0]:a+=300
  if sid.startswith('f-') and any(w.startswith('r') and ('-'+w+'-') in sid for w in t[0]):a+=95
  if a>0 and sid.startswith('f-'):a+=8
  items.append((a,-ix,r));ix+=1
 return choose(items,n)
def find_extra(c,q,tbl,studies,n):
 t=terms(q);items=[]
 for i,r in enumerate(c.execute('select doc from '+tbl)):
  x=json.loads(r[0]);k=x['study']
  score=4*relevance(x['title'],t)+relevance(' '.join(str(v) for key,v in x.items() if key not in ('source','verification')),t)
  if k in studies:score+=60
  if k.split('-')[1:2] and k.split('-')[1] in studies:score+=22
  if k in studies:score+=max(0,8-studies.index(k))
  items.append((score,-i,x))
 return choose(items,n)
def lean(c,q,n=6,ids=()):
 a,b,_=terms(q)
 words=list(dict.fromkeys(w for w in a+b if re.match('[a-z]',w) and not re.fullmatch(r'r\d+|f-.*',w) and len(w)>2))
 values=[];seen=set()
 def add(rows):
  for row in rows:
   k=(row['code_hash'],row['qualified'])
   if k not in seen:
    seen.add(k);values.append(dict(row))
   if len(values)>=n:break
 if words:
  clauses=' or '.join('name=? collate nocase or qualified=? collate nocase' for w in words)
  add(c.execute('select * from decls where '+clauses+' order by important desc,id desc limit 80',[x for w in words for x in (w,w)]))
 if len(values)<n:
  if not ids:ids=[x['id'] for x in find_studies(c,q,5)]
  for sid in sorted(ids,key=lambda s:0 if s.startswith('F-') else 1):
   if len(values)>=n:break
   add(c.execute("select * from decls where study=? and important=1 order by id desc limit 24",(sid,)))
 if len(values)<n and words:
  add(c.execute('select * from decls where '+' or '.join('instr(lower(qualified),?)>0' for _ in words)+' order by important desc,id desc limit 80',words))
 return values[:n]
def excerpt(s,words,n=148):
 k=next((fold(s).find(w) for w in words if w in fold(s)),0);k=max(k-28,0)
 return ('…' if k else '')+short(clean(s[k:]),n)
def find_chats(q,n=6,exclude=None):
 if not (BASE/'dialogs.db').exists():return []
 t=terms(q);a,b,z=t
 if not a:return []
 hit={};weights={}
 study_by_thread={}
 if TARGET.is_file():
  with closing(research()) as rdb:
   for item in find_studies(rdb,q,9):
    if item.get('thread_id'):study_by_thread.setdefault(item['thread_id'],item)
 with closing(db(ro=True)) as c:
  for r in c.execute("select id,title,updated,provider,summary,local,kind from threads order by updated desc"):
   k=r['id']
   if k==exclude:continue
   score=4*relevance(r['title'],t)+2*relevance(r['summary'],t)+relevance(r['local'],t)
   if k.lower().startswith(q.lower()) and len(q)>5:score+=1000
   if r['kind']=='exec':score*=.35
   hit[k]={**dict(r),'snippet':'','turnid':''};weights[k]=score
   if k in study_by_thread:
    linked=study_by_thread[k]
    hit[k]['title']=linked['id']+' · '+linked['title']
    hit[k]['study']=linked['id']
    weights[k]+=400 if fold(linked['id']) in a else min(27,relevance(linked['title']+' '+linked['summary'],t))
  needles=list(dict.fromkeys(a+b+z))[:28]
  long=[w for w in needles if len(w)>=3]
  small=[w for w in needles if len(w)<3]
  def matches():
   if long:
    yield from c.execute('select tid,turnid,turns.body body from fragments join turns on fragments.rowid=turns.rowid where fragments match ? limit 1200',(' OR '.join('"'+w.replace('"','""')+'"' for w in long),))
   if small:
    yield from c.execute('select tid,turnid,body from turns where '+' OR '.join('instr(lower(body),?)' for _ in small)+' limit 1500',small)
  best={}
  for r in matches():
   k=r['tid']
   if k not in hit:continue
   sc=relevance(r['body'],t)
   if sc>best.get(k,0):
    best[k]=sc;hit[k].update(snippet=excerpt(r['body'],needles),turnid=r['turnid'])
 return choose([(weights[k]+1.5*best.get(k,0),-v['updated'],v) for k,v in hit.items()],n)
def passages(c,q,n=5):
 a,b,z=terms(q);words=[w for w in a if len(w)>=3]
 if words:
  results=c.execute("select body,path,line from passages where passages match ? order by rank limit ?",(' OR '.join('"'+w+'"' for w in words),n))
 else:
  w=a[0] if a else q
  results=c.execute('select body,path,line from passages where instr(lower(body),?)>0 limit ?',(w,n))
 return [dict(r,body=excerpt(r['body'],a,280)) for r in results]
def graph(c,sid,depth=1,history=False):
 seen=set();queue=[sid];result=[]
 for _ in range(depth):
  nxt=set()
  for key in sorted(queue):
   if key in seen:continue
   seen.add(key)
   for r in c.execute("select doc from edges where src=? or dst=? order by case when kind='定理演化' then 0 else 1 end",(key,key)):
    x=json.loads(r[0])
    if not history and x['kind']=='调度':continue
    if x not in result:result.append(x)
    nxt.update([x['from'],x['to']])
  queue=nxt-seen
 return result
def brief(q,n=4,with_chat=True,idea_mode=''):
 with closing(research()) as c:
  found=find_studies(c,q,n+3)
  names=lean(c,q,n,[r['id'] for r in found])
  # Explicit Lean names can find a study whose natural-language title doesn't mention the identifier.
  direct=[r['study'] for r in names if fold(r['name']) in fold(q) or fold(r['qualified']) in fold(q)]
  for k in reversed(direct):
   found=[json.loads(c.execute('select doc from studies where id=?',(k,)).fetchone()[0])]+[x for x in found if x['id']!=k]
  ids=[x['id'] for x in found]
  e=[]
  for sid in ids[:3]:
   for x in graph(c,sid):
    if x not in e and x['kind']=='定理演化':e.append(x)
  from candidate_review import Review,FILE,matches_mode
  from prep_review import topic_context
  review=Review(c,BASE/FILE)
  explicit=q.removeprefix('MA:')
  exact=review.ideas.get(explicit)
  if exact:
   pool=[exact]
  elif not q and idea_mode:
   pool=list(review.ideas.values())
  else:
   pool=find_extra(c,q,'ideas',ids,len(review.ideas))
   if re.fullmatch(r'\d+\.\d+',q):
    # Match decimal labels as whole tokens.
    token=re.compile(r'(?<![\d.])'+re.escape(q)+r'(?![\d.])')
    pool=[x for x in review.ideas.values() if token.search(' '.join(
          [x['question'],x['title'],review.entries.get(x['id'],{}).get('spec',{}).get('remaining','')]))]
   if re.fullmatch(r'R\d+',q,re.I):
    pool=[v for v in pool if q.upper() in v['study'].split('-') or
          q.upper() in v['id'].split('-') or q.upper() in review.records[v['study']].get('tags',[])]
  found,pool=topic_context(c,q,found,pool,n)
  if not idea_mode and q and not re.fullmatch(r'R\d+',q,re.I):
   # For an exact subject search, retain the matching archived question.
   pool=pool[:n]
  visible=[r for r in review.project(pool) if matches_mode(r,idea_mode)]
  if idea_mode in ('review','suspect'):
   visible.sort(key=lambda r:0 if r['freshness'].get('review') else 1)
  if not exact and re.fullmatch(r'R\d+',q,re.I):
   visible.sort(key=lambda r:(r['freshness']['stale'],r['freshness']['state']!='current'))
  items=dict(cases=find_extra(c,q,'cases',ids,n),ideas=visible[:n])
  result={'studies':found[:n],'edges':e[:6],'lean':names,**items}
  if with_chat:result['chats']=find_chats(q,min(n,4))
  if not found and q:result['passages']=passages(c,q,n)
  return result
def direction_cards(q,n=4,mode=''):
 """Build source-linked prompts using current candidate ideas, matched counterexamples and endpoints."""
 r=brief(q,n,False,mode);cards=[]
 for idea in r['ideas']:
  k=idea['study']
  near=[x for x in r['cases'] if x['study']==k]
  def family(x):
   return x.split('-')[1] if x.startswith('F-') else x
  if not near:near=[x for x in r['cases'] if family(x['study'])==family(k)]
  cards.append({**idea,'check':[x['id']+' · '+x['statement'] for x in near[:2]],'label':idea['freshness']['label']})
 if mode or cards or re.fullmatch(r'\d+\.\d+',q):return cards
 if not cards:
  for x in r['cases'][:n]:
   cards.append(dict(title='界定反例的适用范围',study=x['study'],question='限定什么条件后可以恢复这条被否定的断言？ '+x['statement'],method='先重放 '+x['id']+'，定位首个失败前提，逐次只改一个假设。',stop='若已有更一般的先例或新假设直接包含结论，则停止。',source=x['source'],label='自动生成的候选问题，未查新'))
 if not cards:
  for x in r['edges'][:n]:
   cards.append(dict(title='寻找推广后最先失效的证明步骤',study=x['to'],question=x['from']+' 到 '+x['to']+' 的条件变化能否只保留一部分？ '+x['relation'],method='对齐原文的对象与结论，只改一个条件。从首条依赖这个条件的引理出发，分别找反例和替代证明。',stop='若较弱条件已由下游结论覆盖或强于已知必要条件，不作新题。',source=x['source'],line=x.get('line',1),label='按演化关系生成的候选问题，未查新'))
 if not cards:
  for x in r['studies'][:n]:
   cards.append(dict(title='检验假设的必要性',study=x['id'],question='哪条适用条件可以削弱，或由最小反例证明不可少？ '+x['limits'],method='对照原文与近期后续，选择一个尚未处理的假设，先证或驳最小特例。',stop='如已被后续覆盖或只是换名，就停止。',source=x['sources'][0],label='自动生成的候选问题，未查新'))
 with closing(research()) as c:
  from candidate_review import Review,FILE
  review=Review(c,BASE/FILE)
  for card in cards:
   card['freshness']=review.assess(dict(card,id=''))
 return cards
