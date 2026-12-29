from privacy import *
import ctypes
def decompress(path):
 z=ctypes.CDLL(r'C:\Program Files\Git\mingw64\bin\libzstd.dll')
 size=ctypes.c_size_t;ptr=ctypes.c_void_p
 class Buffer(ctypes.Structure):_fields_=[('addr',ptr),('size',size),('pos',size)]
 def fn(name,r,*args):
  f=getattr(z,'ZSTD_'+name);f.restype=r;f.argtypes=list(args);return f
 new=fn('createDStream',ptr);free=fn('freeDStream',size,ptr);decomp=fn('decompressStream',size,ptr,ctypes.POINTER(Buffer),ctypes.POINTER(Buffer))
 st=new()
 if not st:raise RuntimeError('zstd memory')
 try:
  fn('initDStream',size,ptr)(st)
  buf=ctypes.create_string_buffer(1024*256);tail=b''
  with path.open('rb') as f:
   while data:=f.read(262144):
    inp=Buffer(ctypes.cast(ctypes.c_char_p(data),ptr),len(data),0)
    while inp.pos<inp.size:
     dest=Buffer(ctypes.cast(buf,ptr),len(buf),0)
     err=decomp(st,ctypes.byref(dest),ctypes.byref(inp))
     if err>2**60:raise ValueError('invalid zstd')
     lines=(tail+buf.raw[:dest.pos]).split(b'\n');tail=lines.pop()
     yield from lines
   if tail:yield tail
 finally:free(st)
def fallback(f):
 p=Path(f)
 if not p.is_file():p=Path(f+'.zst')
 if not p.is_file() or not any(q in p.resolve().parents for q in (HOME/'sessions',HOME/'archived_sessions')):return [],False
 data=decompress(p) if p.name.endswith('.zst') else p.open('rb')
 rows=[];turn='';done=False;event=[]
 try:
  for line in data:
   if b'"response_item"' not in line[:140] and b'"event_msg"' not in line[:140]:continue
   if not any(tok in line[:460] for tok in (b'"message"',b'"task_started"',b'"task_complete"',b'"turn_aborted"',b'"user_message"')):continue
   try:j=json.loads(line);v=j['payload'];kind=v['type']
   except (KeyError,ValueError,TypeError):continue
   if j['type']=='event_msg':
    if kind=='task_started':turn=v.get('turn_id','');done=False
    if kind=='task_complete':
     done=True
     if v.get('last_agent_message'):event.append((v.get('turn_id',turn),'a',v['last_agent_message']))
    if kind=='user_message' and isinstance(v.get('message'),str):event.append((turn,'u',v['message']))
   elif kind=='message' and not str(v.get('id','')).startswith('call_'):
    role=v.get('role')
    if role!='user' and not (role=='assistant' and v.get('phase') in ('final_answer',None)):continue
    txt=' '.join(x.get('text','') for x in v.get('content') or [] if x.get('type') in ('input_text','output_text') and not x.get('text','').strip().startswith(HIDDEN))
    if txt:rows.append((turn,role[0],txt))
 finally:
  if hasattr(data,'close'):data.close()
 if (not rows or not any(r[1]=='a' for r in rows)) and event:rows=event
 return rows,done or bool(rows and rows[-1][1]=='a')
