"""Build a content-deduplicated, provenance-preserving research snapshot."""
from base import *
import lean_index,zlib,collections,html
from contextlib import closing
TARGET=BASE/'research.db'
def research():
 return db('research.db',True)
def schema(c):
 c.executescript("""
 pragma journal_mode=DELETE;
 pragma synchronous=NORMAL;
 create table studies(id text primary key,doc text);
 create table cases(id text primary key,study text,doc text);
 create table ideas(id text primary key,study text,doc text);
 create table edges(src text,dst text,kind text,doc text);
 create index edges_src on edges(src);
 create index edges_dst on edges(dst);
 create table blobs(digest text primary key,bytes integer,encoded blob);
 create table files(study text,path text,category text,digest text,primary key(study,path));
 create index file_hash on files(digest);
 create table decls(id integer primary key,study text,path text,line integer,kind text,name text,qualified text,signature text,code_hash text,important integer);
 create index decl_name on decls(name collate nocase);
 create index decl_study on decls(study);
 create index decl_digest on decls(code_hash);
 create table name_hits(a integer,b integer,primary key(a,b)) without rowid;
 create index hits_b on name_hits(b);
 create table imports(study text,path text,module text);
 create table candidate_cases(study text,path text,line integer,body text);
 create virtual table passages using fts5(body,path unindexed,line unindexed,digest unindexed,tokenize='trigram');
 create table stats(doc text);
 create table proof_tool_picks(study text primary key,version integer,pin text,refs text);
 """)
def compile_data():
 rows=[]
 extra=BASE/'additions'
 if extra.is_dir():
  for p in sorted(extra.glob('*.json')):
   doc=json.loads(p.read_text('utf-8-sig'))
   if not isinstance(doc,dict) or not doc.get('custom') or not re.fullmatch('A-[A-Za-z0-9-]{1,70}',doc['id']):raise ValueError('Expected a local research record A-...')
   rows.append(doc)
 ids={r['id'] for r in rows}
 if len(ids)!=len(rows):raise ValueError('重复记录编号')
 cx,ideas,edges=[],[],[]
 for r in rows:
  key=r['id']
  for k in ['sources','roots','tags','parents']:r.setdefault(k,[])
  if not all(Path(p).exists() for p in r['roots']):raise FileNotFoundError('Lean 来源缺失 '+key)
  if not r['sources'] or not all(Path(q).is_file() for q in r['sources']):raise FileNotFoundError(key)
  for k in ['title','summary','limits','status','verification']:
   if not isinstance(r.get(k),str):raise ValueError(k+' '+key)
  for p in r['parents']:
   edges.append({'from':p,'to':key,'kind':'研究承接','relation':r.get('parent_basis','后续研究，非逻辑蕴含'),'source':r['sources'][0],'line':1})
  for e in r.get('evolution',[]):edges.append({'kind':'定理演化',**e})
  if r.get('custom'):
   for e in r.get('examples',[]):cx.append({**e,'study':key})
   for e in r.get('ideas',[]):ideas.append({**e,'study':key})
 for item in cx+ideas+edges:
  for k in ['study','from','to']:
   if k in item and item[k] not in ids:raise ValueError(str(item))
  if not Path(item['source']).is_file():raise FileNotFoundError(item['source'])
 return rows,cx,ideas,list({out(e):e for e in edges}.values())
def chunks(text):
 buf=[];n=0;start=1
 for i,line in enumerate(text.splitlines(),1):
  if not line.strip():continue
  if not buf:start=i
  buf.append(line);n+=len(line)
  if n>=720:
   yield start,'\n'.join(buf)[:4000];buf=[];n=0
 if buf:yield start,'\n'.join(buf)
def build(registering=None):
 with lock('research') as ok:
  if not ok:raise RuntimeError('research build in progress')
  rows,cx,ideas,edges=compile_data()
  dst=BASE/('research-'+str(time.time_ns())+'.tmp')
  seen=set();scanned={};snap=0
  with closing(sqlite3.connect(dst)) as c:
   schema(c)
   c.executemany("insert into edges values(?,?,?,?)",((e['from'],e['to'],e['kind'],out(e)) for e in edges))
   for tbl,items in [('cases',cx),('ideas',ideas)]:
    c.executemany('insert into '+tbl+' values(?,?,?)',((e['id'],e['study'],out(e)) for e in items))
   for r in rows:
    key=r['id']
    leans=lean_index.leanpaths(r)
    docs=set(r['sources'])
    docs.update(e['source'] for e in edges if e['to']==key)
    docs.update(e['source'] for e in cx+ideas if e['study']==key)
    files=sorted(docs|set(leans))
    names={x['name'].split('.')[-1] for x in r.get('main_claims',[]) if 'evidence' not in x}
    pinned={e['source'] for x in r.get('main_claims',[])
            for e in x.get('evidence',[]) if e['kind']=='lean'}
    specs=[];dids=[];seen_here=set()
    for p in files:
     path=Path(p);suffix=path.suffix.lower()
     islean=suffix=='.lean'
     raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
     c.execute('insert into files values(?,?,?,?)',(key,p,'lean' if islean else 'document',digest))
     new=digest not in seen
     if new:
      seen.add(digest);snap+=len(raw)
      c.execute('insert into blobs values(?,?,?)',(digest,len(raw),zlib.compress(raw,3)))
     # Preserve the locator when a claim references a byte-identical copy.
     if digest in seen_here and p not in pinned:continue
     seen_here.add(digest)
     if suffix not in ('.lean','.md','.tex','.csv','.txt','.html','.py'):continue
     text=raw.decode('utf-8-sig','replace')
     if suffix=='.html':text=html.unescape(re.sub(r'(?is)<(?:style|script).*?</(?:style|script)>|<[^>]+>',' ',text))
     if not islean:
      if new and len(raw)<800000:
       c.executemany('insert into passages values(?,?,?,?)',((body,p,i,digest) for i,body in chunks(text)))
      if suffix in ('.md','.tex'):
       for i,line in enumerate(text.splitlines(),1):
        if 12<=len(line)<=800 and re.search(r'反例|反模型|counterexample|countermodel',line,re.I) and not re.search(r'未找到|未发现|没有找到|征集|尚未构造|暂无|未能找到',line):
         c.execute('insert into candidate_cases values(?,?,?,?)',(key,p,i,clean(line)))
      continue
     if digest not in scanned:scanned[digest]=list(lean_index.scan(text))
     a=scanned[digest]
     if a:
      c.executemany('insert into imports values(?,?,?)',((key,p,imp) for imp in set(a[0][-1])))
     for d in a:
      i,kind,name,qual,sig,hashcode,_,_=d
      main=int(name in names or name.split('.')[-1] in names or kind in ('theorem','lemma'))
      row=c.execute('insert into decls values(NULL,?,?,?,?,?,?,?,?,?)',(key,p,i,kind,name,qual,sig,hashcode,main))
      dids.append(row.lastrowid);specs.append(d)
    c.executemany('insert or ignore into name_hits values(?,?)',((dids[i],dids[j]) for i,j in lean_index.lexical(specs)))
    if r.get('custom') and r.get('main_claims'):
     from claim_evidence import project
     project(c,r,registering==key)
    if 'methods' in r or 'method_uses' in r:
     from method_view import validate_archived
     validate_archived(c,r)
    r['declarations']=len(dids);r['lean_paths']=len(leans)
    c.execute("insert into studies values(?,?)",(key,out(r)))
    if r.get('custom'):
     from proof_tools import cache_record
     cache_record(c,r)
   def num(q):return c.execute(q).fetchone()[0]
   stats={'built':stamp(),'rounds':sum(not r['parents'] for r in rows),'followups':sum(bool(r['parents']) for r in rows),'studies':len(rows),'examples':len(cx),'ideas':len(ideas),
    'edges':len(edges),'relations':dict(c.execute('select kind,count(*) from edges group by kind')),
    'theorems':num('select count(distinct qualified||char(0)||code_hash) from decls'),'occurrences':num('select count(*) from decls'),
    'unique_proofs':num("select count(distinct qualified||char(0)||code_hash) from decls where kind in ('lemma','theorem')"),
    'hits':num('select count(*) from name_hits'),'sources':num('select count(distinct path) from files'),
    'leanfiles':num("select count(distinct path) from files where category='lean'"),'blobs':len(seen),'bytes':snap,
    'candidate_lines':num('select count(*) from candidate_cases')}
   c.execute('insert into stats values(?)',(out(stats),));c.commit()
   if c.execute('pragma quick_check').fetchone()[0]!='ok':raise ValueError('DB integrity')
  for i in range(20):
   try:os.replace(dst,TARGET);break
   except PermissionError:time.sleep(1)
  else:raise PermissionError('database busy')
  atomic(BASE/'coverage.json',json.dumps(stats,ensure_ascii=False,indent=2))
  return stats
if __name__=='__main__':print(out(build()))
