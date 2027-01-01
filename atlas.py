"""MathAtlas command line. Read-only by default. No network calls in search, prep or rebuild."""
import argparse,sys,json
from retrieve import *
import dialogs,display,writer_queue
def show(items,limit=20):
 for r in items[:limit]:
  if 'turnid' in r:
   print('◆',r['title'],'·',stamp(r['updated'])[:10],r['provider'],r['id'])
   print(' ',r['summary'])
   if r.get('snippet'):print('  命中',r['snippet'],'·',r.get('turnid',''))
   print('  codex://threads/'+r['id'])
  elif 'signature' in r:print('#'+str(r['id']),r['study'],r['qualified'],r['signature'],'\n ',r['path']+'#L'+str(r['line']))
  elif 'from' in r:print(r['from'],'→',r['to'],r['kind'],'·',r['relation'],'\n ',r['source']+'#L'+str(r['line']))
  elif 'witness' in r:
   print('×',r['id'],r['study'],r['statement'],'\n ',r['witness'],'\n  适用范围',r['scope'],'\n ',r['source']+'#L'+str(r.get('line',1)))
  elif 'method' in r:
   print('?',r.get('id',''),r.get('study'),r.get('label','候选方向'),r['question'],'\n ',r['method'],'\n  停止条件',r['stop'])
   if r.get('freshness'):
    from candidate_review import describe
    print(' ',describe(r['freshness']))
   if r.get('check_successors'):print('  相关后继',*r['check_successors'])
   if r.get('check'):print('  先核对',*r['check'])
   print(' ',r['source']+'#L'+str(r.get('line',1)))
  elif 'body' in r:print('•',r.get('study',''),r.get('path','')+'#L'+str(r.get('line',1)),r['body'])
  else:
   print('◆',r['id'],r['title'],'·',r['status'],'\n ',r['summary'],'\n  范围',r['limits'],'\n ',r['sources'][0])
def compact_index(result,cmd):
 """Navigation only. Keep all hits and boundaries, defer snippets of proofs."""
 fields={
  'studies':'id title status summary limits',
  'edges':'from to kind relation',
  'lean':'id study kind qualified',
  'cases':'id study statement scope',
  'ideas':'id study question stop check_successors follow_count freshness',
  'passages':'path line body',
  'chats':'id study title provider',
 }
 from compact_view import pick
 compact={k:[pick(r,fields[k]) for r in rows] for k,rows in result.items()}
 from compact_view import short_review
 if 'ideas' in compact:compact['ideas']=[short_review(r) for r in compact['ideas']]
 for old,item in zip(result.get('chats',[]),compact.get('chats',[])):
  item['date']=stamp(old['updated'])[:10]
  if cmd=='recall':
   # Local summaries often repeat the title verbatim. Prefer the actual hit.
   snippet=old.get('snippet','')
   if not snippet or snippet.strip('…') in old['title']:snippet=old.get('summary','')
   if snippet.startswith(old['title']):snippet=snippet[len(old['title']):].lstrip()
   if snippet:item['hint']=snippet
 compact['_view']='精简线索，核证去掉 --compact。候选待核，连线不代表证明，对话仅限本机。'
 return compact


def run(a):
 cmd=a.command;q=a.query.strip();n=max(1,min(a.n,100))
 if cmd in ('methods','tools'):
  from method_view import Book,CATALOG
  with closing(research()) as c:
   key=q if re.fullmatch(r'(?:R\d+|[AFM]-[\w.-]+)',q,re.I) else ''
   book=Book(c,BASE/CATALOG)
   if cmd=='tools':
    from proof_tools import Tools,REVIEW
    if a.target:raise ValueError('请用 methods --target 检查具体迁移')
    result=Tools(c,BASE/REVIEW,book).page(c,key,'' if key else q,a.mode,n,a.offset)
   else:
    result=book.page(key,'' if key else q,a.mode,n,a.offset,a.target)
   result['snapshot']=json.loads(c.execute('select doc from stats').fetchone()[0])['built']
   return result
 if cmd in ['status','sync','build','render']:
  if cmd=='build':
   stats=build(wait=getattr(a,'wait',writer_queue.DEFAULT_WAIT))
   display.after_write(stats)
  else:
   if cmd=='sync':dialogs.sync(a.full,include_chats=a.include_chats)
   if cmd!='status':display.render()
   stats=published_stats()
  return dict(math=stats,dialogs=dialogs.status(),
              writers=dict(active_or_waiting=writer_queue.count(BASE),
                           publication_pending=pending_file().exists()))
 if cmd=='ideas' and getattr(a,'mode',''):
  from candidate_review import LABELS
  if a.mode not in (*LABELS,'all','active','stale'):raise ValueError('请核对候选筛选方式')
  return {'ideas':direction_cards(q,n,a.mode)}
 if not q:raise ValueError('请提供课题、术语或编号')
 if cmd=='recall':return {'chats':find_chats(q,n)}
 if cmd=='prep':return brief(q,n,not a.math_only)
 if cmd=='ideas':return {'ideas':direction_cards(q,n)}
 with closing(research()) as c:
  if cmd=='graph':return {'edges':graph(c,q.upper(),min(max(a.depth,1),5),True)}
  if cmd=='lean':return {'lean':lean(c,q,n)}
  if cmd=='docs':return {'passages':passages(c,q,n)}
  if cmd=='cases':
   ids=[r['id'] for r in find_studies(c,q,6)]
   return {'cases':find_extra(c,q,'cases',ids,n)}
  if cmd=='candidates':
   return {'仅供筛查的原文命中':[dict(r) for r in c.execute('select * from candidate_cases where study=? or instr(lower(body),?)>0 limit ?',(q.upper(),q.lower(),n))]}
  if cmd=='refs':
   return {'同项目源码名称命中，并非内核依赖':[dict(r) for r in c.execute("select d.* from decls d join name_hits r on d.id=r.a where r.b=? limit ?",(int(q),n))]}
  if cmd in ('detail','trace'):
   r=c.execute('select id,doc from studies where id=?',(q,)).fetchone()
   if not r:
    matches=c.execute('select id,doc from studies where id=? collate nocase limit 2',(q,)).fetchall()
    if len(matches)>1:raise ValueError('研究编号有歧义，请核对大小写')
    if not matches:raise ValueError('找不到这个研究编号')
    r=matches[0]
   if cmd=='detail':return json.loads(r[1])
   from claim_evidence import trace
   return trace(c,r[0],a.target)
  if cmd=='source':
   r=c.execute('select d.line,f.path,b.encoded,b.digest from decls d join files f on f.study=d.study and f.path=d.path join blobs b on b.digest=f.digest where d.id=?',(int(q),)).fetchone()
   if not r:raise ValueError('找不到这个声明编号')
   data=zlib.decompress(r['encoded'])
   if hashlib.sha256(data).hexdigest()!=r['digest']:raise ValueError('来源摘要校验失败')
   lines=data.decode('utf8','replace').splitlines()
   start=max(0,r['line']-6)
   return {'source':r['path'],'line':r['line'],'sha256':r['digest'],'text':'\n'.join(f'{i+1} {lines[i]}' for i in range(start,min(len(lines),r['line']+n)))}
  if cmd=='search':
   return {'studies':find_studies(c,q,n),'passages':passages(c,q,n),'lean':lean(c,q,n)}
 raise ValueError(cmd)
def main():
 if sys.stdout and hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
 ap=argparse.ArgumentParser(description='MathAtlas 本地索引。prep 综合查询 · recall 对话 · docs 文稿 · lean 声明 · ideas 候选方向')
 ap.add_argument('command',choices='prep recall graph cases candidates lean docs search ideas refs source detail trace status build sync render methods tools modules proofpaths lemmas'.split())
 ap.add_argument('query',nargs='?',default='')
 ap.add_argument('-n',type=int,default=4);ap.add_argument('--depth',type=int,default=1)
 ap.add_argument('--json',action='store_true');ap.add_argument('--full',action='store_true')
 ap.add_argument('--mode',default='',help='ideas 可用 stale / solved / refuted / narrowed / suspect / review / current / active / all。proofpaths 支持 joint / calls / effects / shared / boundaries / drafts / pending。tools 可筛 proof / review / paper / auto / lean，methods 可筛 proof / internal / blocked / revision / leads 等')
 ap.add_argument('--target',default='',help='methods 同时核对一个目标题，trace 限定本登记的子主张编号')
 ap.add_argument('--offset',type=int,default=0)
 ap.add_argument('--math-only',action='store_true')
 ap.add_argument('--compact',action='store_true',help='prep / recall / ideas / tools / methods 仅输出精简 JSON 索引，省略证明与长引文')
 ap.add_argument('--scope',type=json.loads,help='lemmas 或 proofpaths 的结构化试算，限本机')
 ap.add_argument('--include-chats',action='store_true',help='仅 sync，明确同意读取本机 Codex 可见对话并写入私有索引')
 ap.add_argument('--wait',type=float,default=argparse.SUPPRESS,help='仅 build，等待写锁的秒数，默认 600，0 表示只尝试一次')
 a=ap.parse_args()
 if hasattr(a,'wait'):
  if a.command!='build':ap.error('--wait 仅用于 build')
  try:writer_queue.validate_wait(a.wait)
  except ValueError as exc:ap.error(str(exc))
 if a.command=='sync' and not a.include_chats:ap.error('如确需索引本机私人对话，请先阅读 GUIDE.md，再加 --include-chats')
 if a.command not in ('build','status','lemmas','proofpaths','recall') and not TARGET.is_file():
  ap.error('请先运行 python -X utf8 atlas.py build 或 python -X utf8 demo.py')
 if a.scope is not None and a.command not in ('lemmas','proofpaths'):ap.error('--scope 仅用于 lemmas 和 proofpaths')
 if a.compact and a.command not in ('prep','recall','ideas','tools','methods','modules','proofpaths','lemmas'):
  ap.error('--compact 仅支持 prep / recall / ideas / tools / methods / modules / proofpaths / lemmas')
 if a.command=='lemmas':
  from mm_lemmas import synthesize,catalogue
  print(out(synthesize(a.scope) if a.scope is not None else catalogue(a.query,a.compact)));return
 if a.command=='proofpaths':
  from proof_match import dispatch,brief
  if a.mode:
   if a.scope is not None:ap.error('试算 --scope 请省略 --mode')
   from method_view import Book,CATALOG
   from proof_calls import page
   with closing(research()) as c:
    result=page(c,BASE,Book(c,BASE/CATALOG),None,a.mode,a.query,max(1,min(a.n,100)),a.offset)
    result['snapshot']=json.loads(c.execute('select doc from stats').fetchone()[0])['built']
  else:result=dispatch(a.query,a.scope,a.compact)
  print(out(brief(result) if a.compact else result));return
 if a.command=='modules':
  from mathmodules_bridge import search as lookup
  with closing(research()) as c:
   hit=c.execute('SELECT doc FROM studies WHERE id=?',(a.query.upper(),)).fetchone()
  print(out(lookup(a.query,json.loads(hit[0]) if hit else None,a.mode,a.n,a.offset,a.compact)));return
 try:result=run(a)
 except RuntimeError as exc:
  if a.command=='build':ap.error(str(exc))
  raise
 external=None
 if a.command=='prep':
  from mathmodules_bridge import preview
  study=next((x for x in result.get('studies',[]) if x['id']==a.query.upper()),None)
  external=preview(a.query,study,a.n)
  if study:
   from proofpaths import hint
   briefpaths=hint(a.query)
   if briefpaths:
    if not external:external={}
    external['proofpaths']=briefpaths
    from mm_lemmas import hint as lemma_hint
    proposals=lemma_hint(a.query)
    if proposals:external['lemmas']=proposals
 if a.compact:
  from compact_view import page_view
  data=page_view(a.command,result) if a.command in ('tools','methods') else compact_index(result,a.command)
  if external:data['_external']=external
  print(out(data));return
 if a.json or a.command in ('status','build','sync','render','detail','trace','source','methods','tools'):
  if external:result['_external']=external
  print(json.dumps(result,ensure_ascii=False,indent=None if a.json else 2));return
 if external:print('外部数学模块 · 详情用 modules 查询',out(external))
 labels={'lean':'Lean 声明定位，核对命名空间和原文件','cases':'反例与适用范围','chats':'本地对话线索，按原文确认','edges':'关系与出处，连线不自动构成证明','studies':'研究记录，原轮和后续分开','ideas':'候选方向，尚需查新及验证','passages':'文稿原文命中'}
 for k,v in result.items():
  print('——',labels.get(k,k),'——')
  if v:show(v,100 if a.command=='graph' else max(a.n,6 if k=='edges' else 1))
  else:print('暂无匹配，换同义词或查原文。')
if __name__=='__main__':main()
