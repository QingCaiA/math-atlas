from catalog import *
def data():
 import dialogs
 with closing(db()) as d:dialogs.init(d)
 with closing(research()) as c,closing(db(ro=True)) as d:
  def records(tab):return [json.loads(x[0]) for x in c.execute('select doc from '+tab)]
  meta=records('stats')[0]
  studies=records('studies')
  hits={}
  for s in studies:
   if s.get('thread_id') and re.fullmatch(r'R\d+',s['id']):hits[s['thread_id']]=s
  chats=[]
  for x in d.execute("select id,title,kind,summary,provider,updated,rounds,archived,local,origin from threads order by updated desc"):
   r=dict(x)
   if r['origin']=='metadata':
    r['title']='[无可用正文] '+r['title']
    if r['provider']!='helium':r['provider']='metadata'
   if r['id'] in hits:
    t=hits[r['id']]
    r['title']=t['id']+' · '+t['title'];r['local']=t['summary']
   if r['provider']!='helium' or r['summary']==r['local']:r['local']=''
   chats.append(r)
  meta.update(threads=len(chats),helium=sum(x['provider']=='helium' for x in chats),built=stamp())
  view=[{k:s[k] for k in ('id','title','summary','status','verification','limits','tags','parents','sources','url','thread_id','linked_threads','questions','doi','notes','declarations','novelty') if k in s} for s in studies]
  from claim_evidence import candidates
  for item,record in zip(view,studies):
   if record.get('custom'):
    for field in ('main_claims','external_refs'):
     if record.get(field):item[field]=record[field]
    links=candidates(c,record,{},local_paths=True)
    if links:item['trace_links']=links
  # Keep namespaces distinct even when source text is identical.
  lemmas={}
  q="""select code_hash,study,qualified,path,line,signature from decls order by important desc,
     case when kind='theorem' then 0 when kind='lemma' then 1 else 2 end,id desc"""
  for digest,study,name,file,line,sig in c.execute(q):
   digest=(digest,name)
   if digest not in lemmas:lemmas[digest]=dict(name=name,study=[study],file=file,line=line,signature=sig)
   elif study not in lemmas[digest]['study']:lemmas[digest]['study'].append(study)
  from candidate_review import Review,FILE
  ideas=Review(c,BASE/FILE).project(records('ideas'))
  return dict(studies=view,examples=records('cases'),edges=records('edges'),ideas=ideas,theorems=list(lemmas.values()),chats=chats,stats=meta)
def after_write(stats):
 try:
  if render(wait=10) is None:stats['render_error']='busy'
 except Exception as exc:stats['render_error']=type(exc).__name__

def render(wait=0):
 deadline=time.monotonic()+wait
 while True:
  with lock('render') as ok:
   if ok:return _render()
  remaining=deadline-time.monotonic()
  if remaining<=0:return
  time.sleep(min(.05,remaining))

def _render():
  obj=data()
  txt=out(obj).replace('<','\u005cu003c').replace('\u2028','\u005cu2028').replace('\u2029','\u005cu2029')
  template=(ROOT/'index.tpl').read_text('utf8')
  assert template.count('/*DATA*/')==1 and '<' not in txt
  page=template.replace('/*DATA*/',txt)
  atomic(BASE/'index.html',page)
  atomic(BASE/'snapshot.json',out(obj['stats']))
  return obj['stats']
if __name__=='__main__':print(out(render()))
