"""Read only user-visible exchanges from Codex. Never read reasoning or tool messages."""
from privacy import *
from archive import fallback
import collections
from contextlib import closing
def init(c):
 c.executescript("""
 create table if not exists threads(
 id text primary key,kind text,title text,archived integer,updated integer,marker text,
 rounds integer,local text,summary text,provider text,version text,excerpt text,
 skipped integer,origin text,done integer,attempts integer default 0,retry integer default 0,
 last_error text default '',summarized integer default 0);
 create table if not exists turns(tid text,turnid text,role text,body text,seq integer);
 create index if not exists iturn on turns(tid);
 create virtual table if not exists fragments using fts5(body, content='turns',content_rowid='rowid',tokenize='trigram');
 create trigger if not exists ins after insert on turns begin insert into fragments(rowid,body) values(new.rowid,new.body);end;
 create trigger if not exists del after delete on turns begin insert into fragments(fragments,rowid,body) values('delete',old.rowid,old.body);end;
 create table if not exists receipts(batch text primary key,at text,model text,n integer,status text,accepted integer,usage text);
 create table if not exists settings(k text primary key,v text);
 """)
def messages(d,tid):
 for row in d.execute("""select turn_id,item_type,item_json from thread_items where thread_id=?
 and (item_type='userMessage' or (item_type='agentMessage' and substr(item_id,1,5)!='call_')) order by rollout_ordinal""",(tid,)):
  tid2,role,raw=row;j=json.loads(raw)
  if role=='userMessage':
   for x in j.get('content',[]):
    if x.get('type') in ('text','input_text') and not x.get('text','').strip().startswith(HIDDEN):yield tid2,'u',x.get('text','')
  elif j.get('phase') in ('final_answer',None) and j.get('text'):yield tid2,'a',j['text']
def sync(full=False, *, include_chats=False):
 if not include_chats:raise ValueError('仅在同意读取本机 Codex 对话时加 --include-chats')
 with lock('ingest') as ok:
  if not ok:return {'busy':True}
  with closing(db()) as c,closing(db(HOME/'state_5.sqlite',True)) as s,closing(db(HOME/'thread_history_1.sqlite',True)) as d:
   init(c);stats=collections.Counter()
   names={}
   try:
    with (HOME/'session_index.jsonl').open('rb') as fp:
     for line in fp:
      try:r=json.loads(line);names[r['id']]=r['thread_name']
      except (ValueError,KeyError):continue
   except OSError:pass
   source=list(s.execute("""select id,source,thread_source,updated_at,updated_at_ms,title,first_user_message,preview,archived,rollout_path
    from threads where source in ('vscode','cli','exec','appServer','codex','app_server','desktop') and coalesce(memory_mode,'enabled')!='disabled'
    order by updated_at desc"""))
   prev={r['id']:r for r in c.execute('select id,title,version,marker,provider,summary,summarized,done,excerpt from threads')}
   known={x['id'] for x in source}
   if not known:raise RuntimeError('Codex source not ready')
   for rec in source:
    tid=rec['id'];pr=prev.get(tid)
    if not re.fullmatch('[a-f0-9-]{36}',tid):continue
    kind='exec' if rec['source']=='exec' else (rec['thread_source'] or 'user')
    if kind not in ('user','agent_created_thread','voice_chat','exec'):kind='user'
    info=d.execute('select turn_id,rollout_ordinal,status,completed_at,final_agent_item_id from thread_turns where thread_id=? order by rollout_ordinal desc limit 1',(tid,)).fetchone()
    title=rec['title'] or names.get(tid,'')
    marker=h(out([rec['updated_at_ms'],rec['archived'],title,list(info or [])]))
    if not full and pr and pr['marker']==marker:continue
    if info and info['status']=='inProgress' and pr and not full:continue
    raw=list(messages(d,tid));done=bool(info and info['status']!='inProgress')
    origin='history'
    if not raw or not info or (info['status']=='completed' and info['final_agent_item_id'] and not str(info['final_agent_item_id']).startswith('call_') and not any(m[0]==info['turn_id'] and m[1]=='a' for m in raw)):
     try:alt,ended=fallback(rec['rollout_path'])
     except Exception as e:
      note('archive_error',thread=tid,tag=type(e).__name__);alt=[];ended=False
     if len(alt)>len(raw):
      raw=alt;origin='archive';done=ended if not info else done
    if not raw:
     raw=[('',r,v) for r,v in [('u',rec['first_user_message']),('a',rec['preview'])] if v]
     origin='metadata';done=bool(not info or info['status']!='inProgress')
    rows=[];skips=0
    for idx,(turn,role,v) in enumerate(raw):
     if not isinstance(v,str):continue
     x,n=scrub(v);skips+=n
     if x:rows.append((turn,role,x,idx))
    t=scrub(title)[0][:108]
    first=next((x[2] for x in rows if x[1]=='u'),'')
    last=next((x[2] for x in reversed(rows) if x[1]=='a'),'')
    local='。'.join(dict.fromkeys(short(x,115).strip('。') for x in [first,last] if x))
    if not local:local=t or ('片段已过滤' if raw else '未发现可用的文字记录')
    excerpt=reduce_text(rows) if kind!='exec' else ''
    if not excerpt and t and kind!='exec' and len(t)>6:excerpt=public(t)
    version=h(excerpt)
    with c:
     c.execute('delete from turns where tid=?',(tid,))
     c.executemany('insert into turns values(?,?,?,?,?)',((tid,*v) for v in rows))
     c.execute('''insert or replace into threads(
       id,kind,title,archived,updated,marker,rounds,local,summary,provider,version,excerpt,
       skipped,origin,done) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
       (tid,kind,t,rec['archived'],rec['updated_at'],marker,len({v[0] for v in rows}),
        local,local,'local',version,excerpt,skips,origin,int(done)))
    stats[origin]+=1;stats['rows']+=len(rows)
   if len(known)>=0.8*len(prev):
    with c:
     for tid in prev.keys()-known:
      c.execute('delete from threads where id=?',(tid,));c.execute('delete from turns where tid=?',(tid,));stats['removed']+=1
   stats['total']=len(source)
   stats['desktop']=sum(r['source']!='exec' for r in source)
   return dict(stats)
def status():
 with closing(db()) as c:
  init(c)
  return {'threads':[dict(r) for r in c.execute("select kind,provider,count(*) n,sum(rounds) turns from threads group by kind,provider")],
   'index':[dict(r) for r in c.execute("select origin,count(*) n,sum(skipped) filtered from threads group by origin")],
   'messages':c.execute('select count(*) from turns').fetchone()[0],
   'calls':[list(r) for r in c.execute('select status,count(*),sum(accepted) from receipts group by status')]}
