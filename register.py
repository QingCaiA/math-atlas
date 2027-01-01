"""Validate and append one local research record. Does not execute any project files."""
from base import *
from catalog import build,research
import catalog,display,writer_queue
from contextlib import closing
ALLOW=['id','title','summary','status','limits','verification','parents','parent_basis','sources','roots','examples','ideas','tags','evolution','thread_id','date','novelty','methods','method_uses','main_claims','external_refs']
def valid(p,folder=False,*,directory):
 if not isinstance(p,str) or not p or p.startswith(('\\\\','//')):
  raise ValueError('需要本地路径')
 path=Path(p)
 if path.drive and not path.is_absolute():raise ValueError('请用完整路径或相对于卡片的路径')
 f=(directory/path).resolve(strict=True)
 if BASE in (f,*f.parents) or HOME in (f,*f.parents) or any(
     part.lower() in {'.git','.ssh','.codex','.env','.aws','.gnupg'} for part in f.parts):
  raise ValueError('请选择普通研究资料目录')
 if folder:
  if not f.is_dir() or f in (ROOT,*ROOT.parents):raise ValueError('请选择单独的 Lean 资料目录')
 elif not f.is_file() or f.suffix.lower() not in {'.md','.txt','.lean','.pdf','.tex','.csv'}:
  raise ValueError('检查来源格式')
 return str(f)
def normalize(r,directory=None):
 directory=directory or Path.cwd()
 if not isinstance(r,dict) or set(r)-set(ALLOW):raise ValueError('检查增量记录字段')
 if not re.fullmatch('A-[A-Z0-9][A-Z0-9-]{0,69}',r.get('id','')):raise ValueError('编号格式应为 A-...')
 for k in ['title','summary','limits','verification','status','parent_basis']:
  if not isinstance(r.get(k),str) or not r[k].strip():raise ValueError('缺少 '+k)
 for k in ['parents','tags','sources','roots','examples','ideas','evolution']:
  if not isinstance(r.setdefault(k,[]),list):raise ValueError(k)
 if not r['sources']:raise ValueError('至少一条来源')
 if not all(isinstance(v,str) and v.strip() for v in r['tags']+r['parents']):raise ValueError('标签和父项应是非空字符串')
 with closing(research()) as c:
  keys={i[0] for i in c.execute('select id from studies')}
  used={i[0] for tab in ('cases','ideas','studies') if c.execute(
        "select 1 from sqlite_master where type='table' and name=?",(tab,)).fetchone()
        for i in c.execute('select id from '+tab)}
 if r['id'] in used:raise ValueError('编号已经登记')
 used.add(r['id'])
 if r['id'] in keys or not set(r['parents'])<=keys:raise ValueError('编号已经登记或父项不存在')
 r['sources']=[valid(p,directory=directory) for p in r['sources']]
 r['roots']=[valid(p,True,directory=directory) for p in r['roots']]
 for k,fields in [('examples','id title statement witness scope verification'),('ideas','id title question method stop'),('evolution','from relation')]:
  for item in r[k]:
   for field in fields.split():
    if not isinstance(item.get(field),str) or not item[field].strip():raise ValueError(k+' 缺少 '+field)
   if k!='evolution':
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]{0,140}',item['id']) or item['id'] in used:raise ValueError('条目编号无效或重复')
    used.add(item['id'])
   item['source']=valid(item.get('source'),directory=directory)
   if item['source'] not in r['sources']:raise ValueError('请将引文来源列入 sources')
   if type(item.get('line')) is not int or item['line']<1:raise ValueError('必须提供行号')
   if k=='evolution':
    if item['from'] not in keys:raise ValueError('起点不在库中')
    item['to']=r['id']
 if 'thread_id' in r and not re.fullmatch('[0-9a-f-]{36}',r['thread_id']):raise ValueError('对话编号无效')
 if 'main_claims' in r or 'external_refs' in r:
  from claim_evidence import check_registration
  check_registration(r,lambda p: valid(p,directory=directory))
 if 'methods' in r or 'method_uses' in r:
  from method_view import check_registration
  import lean_index
  check_registration(r,r['sources']+lean_index.leanpaths(r),lean_index.scan)
 r['custom']=True
 return r
def register(path,dry=False,*,wait=writer_queue.DEFAULT_WAIT):
 # Pin the input now. Validate IDs, parents and evidence against the snapshot
 # current at admission. Preflight does not reserve a place or an ID.
 writer_queue.validate_wait(wait)
 path=Path(path).resolve(strict=True)
 raw=json.loads(path.read_text('utf-8-sig'))
 if dry:return {'valid':normalize(raw,path.parent)['id']}
 with catalog.writer(wait):
  r=normalize(raw,path.parent)
  stats=catalog._rebuild(r['id'],r)
 display.after_write(stats)
 return stats

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description='从本地可信的 UTF-8 JSON 卡片登记一项研究')
 ap.add_argument('card',type=Path)
 mode=ap.add_mutually_exclusive_group()
 mode.add_argument('--check',action='store_true',help='按当前快照预检，不排队或预留编号')
 mode.add_argument('--wait',type=float,default=writer_queue.DEFAULT_WAIT,help='等待写锁的秒数，默认 600，0 表示只尝试一次')
 args=ap.parse_args()
 try:print(out(register(args.card,args.check,wait=args.wait)))
 except Exception as e:ap.error(str(e))
