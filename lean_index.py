"""Conservative source parser. Name hits are navigation aids, not proof dependencies."""
from base import *
import collections,functools
SKIP={'.git','.lake','lake-packages','build','dist','target','node_modules','venv','.venv','__pycache__','vendor','toolchain','third_party','mathlib4','dependencies','packages'}
def leanpaths(r):
 found=set()
 for p in r.get('roots',[])+r.get('lean_files',[]):
  p=Path(p)
  if p.is_file():
   if p.suffix=='.lean':found.add(str(p))
   continue
  if not p.exists():continue
  for root,folders,files in os.walk(p):
   folders[:]=[d for d in folders if d.lower() not in SKIP and not d.startswith('.') and not (Path(root)/d).is_symlink()]
   for file in files:
    if file.endswith('.lean') and file != 'lakefile.lean' and not (Path(root)/file).is_symlink():
     found.add(str(Path(root)/file))
 return sorted(found)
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
   return (sig if len(sig)<=4000 else sig[:4000]+'…'),text[i+2:]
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
  sig,proof=split_sig(raw[:16000])
  yield (i+1,kind,name,qualified,sig,h(raw),proof[:12000],imports)
def lexical(decls):
 # Same-study, unambiguous, nontrivial name occurrences only.
 hits=collections.defaultdict(list)
 for i,d in enumerate(decls):
  for name in {d[2],d[3],d[2].split('.')[-1]}:
   if len(name)>=6:hits[name].append(i)
 unique={k:a[0] for k,a in hits.items() if len(a)==1}
 for i,d in enumerate(decls):
  if d[1] not in ('lemma','theorem'):continue
  used=set()
  for word in re.findall(r"[\w']+(?:\.[\w']+)*",d[6]):
   if len(word)<6:continue
   ix=unique.get(word,unique.get(word.split('.')[-1]))
   if ix is not None and ix!=i and ix not in used:
    yield i,ix
    used.add(ix)
