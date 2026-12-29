"""Local-only storage for MathAtlas. No raw chat logs or model credentials."""
from pathlib import Path
import os,sqlite3,time,sys,json,hashlib,contextlib,re
ROOT=Path(__file__).resolve().parent
BASE=ROOT/'vault'
BASE.mkdir(exist_ok=True)
HOME=Path.home()/'.codex'
def stamp(t=None):
 return time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(t))
def out(s):return json.dumps(s,ensure_ascii=False,separators=(',',':'),default=str)
def h(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def atomic(path,data):
 tmp=path.with_name(path.name+'.'+str(os.getpid())+'.tmp')
 tmp.write_text(data,encoding='utf-8')
 os.replace(tmp,path)
def db(path='dialogs.db',ro=False):
 path=BASE/path
 c=sqlite3.connect(path.as_uri()+('?mode=ro' if ro else ''),uri=True,timeout=25)
 c.row_factory=sqlite3.Row
 if ro:c.execute("pragma query_only=ON")
 else:
  c.execute('pragma journal_mode=WAL')
  c.execute('pragma synchronous=NORMAL')
 return c
@contextlib.contextmanager
def lock(name):
 # Advisory lock on a stable sidecar, released by the OS when a process exits.
 with (BASE / (name + '.lock')).open('a+b') as f:
  try:
   if os.name == 'nt':
    import msvcrt
    f.seek(0)
    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
   else:
    import fcntl
    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
  except (BlockingIOError, PermissionError):
   yield False
   return
  yield True
def clean(t):return re.sub(r'\s+',' ',t or '').strip()
def note(kind,**facts):
 p=BASE/'activity.jsonl'
 if p.exists() and p.stat().st_size>2000000:os.replace(p,BASE/'previous.jsonl')
 with p.open('a',encoding='utf8') as f:f.write(out(dict(at=stamp(),kind=kind,**facts))+'\n')
