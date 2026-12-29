"""Read-only source span parser, derived from MathAtlas lean_index. No elaboration.
Keep declaration boundaries identical to validate code_hash from old archives.
"""
import re, hashlib

def clean(s):
    return ' '.join(s.split())

def h(raw):
    return hashlib.sha256(raw.encode('utf8')).hexdigest()

DECL=re.compile(r"^\s*(?:@\[[^\n]*?\]\s*)?(?:(?:private|public|protected|noncomputable|unsafe|partial|local|scoped)\s+)*(theorem|lemma|def|abbrev|structure|inductive|axiom|opaque|class)\s+([A-Za-z_\u0080-\uffff][\w'.\u0080-\uffff]*|«[^»]+»)")
STOP=re.compile(r'^(?:@\[|#|end\b|namespace\b|variable\b|section\b|open\b|import\b|instance\b|example\b|set_option\b)')
def uncomment(lines):
 depth=0
 for line in lines:
  if depth==0 and '/-' not in line:
   yield line.split('--',1)[0].rstrip();continue
  i=0;buf=''
  while i<len(line):
   j=line.find('/-',i);k=line.find('-/' if depth else '--',i)
   if j>=0 and (k<0 or j<k):
    if not depth:buf+=line[i:j]
    depth+=1;i=j+2
   elif k>=0:
    if not depth:buf+=line[i:k];break
    depth-=1;i=k+2
   else:
    if not depth:buf+=line[i:]
    break
  yield buf
def split_sig(text):
 # Ignore binder assignments as well as top-level lets in a result type.
 depth=0;lets=0
 for i,c in enumerate(text):
  if c in '({[⦃':depth+=1
  if c in ')}]⦄':depth=max(0,depth-1)
  if not depth and c=='l' and text[i:i+3]=='let' and (i==0 or not (text[i-1].isalnum() or text[i-1]=='_')) and text[i+3:i+4].isspace():lets+=1
  if not depth and text[i:i+2]==':=':
   if lets:lets-=1;continue
   sig=clean(text[:i])
   return sig,text[i+2:]
 return clean(text.split('\nwhere')[0])[:1800],''
def scan(text):
 lines=list(uncomment(text.splitlines()))
 starts=[];path=[];imports=[]
 for i,s in enumerate(lines):
  if not s.strip():continue
  z=s.strip()
  if z.startswith('import '):imports+=z.split()[1:]
  if z.startswith('namespace '):path.append(z.split()[1])
  elif z.startswith('section ') or z=='section':path.append('')
  elif z=='end' or z.startswith('end '):
   if path:path.pop()
  d=DECL.match(s)
  if d:starts.append((i,d[1],d[2],'.'.join([x for x in path if x]+[d[2]])))
  elif STOP.match(s):starts.append((i,'','',''))
 starts.append((len(lines),'','',''))
 for j,(i,kind,name,qualified) in enumerate(starts[:-1]):
  if not kind:continue
  raw='\n'.join(lines[i:starts[j+1][0]])
  sig,proof=split_sig(raw)
  yield (i+1,kind,name,qualified,sig,h(raw),proof,starts[j+1][0])
