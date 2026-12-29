"""Read only a checked data file. No plug-in imports, network or database writes."""
import functools,hashlib,json,re
from copy import deepcopy
if __package__:
 from .mm_pack import pack,suggestions,PIN
else:
 from mm_pack import pack,suggestions,PIN
from pathlib import Path
BASE=Path(__file__).resolve().parent/'data'
RULES=[
 ('单射|满射|双射|映射|基数|有限集|injective|surjective|bijective','count','','请核对定义域、陪域和有限性。'),
 ('匹配|互异代表|Hall','hall graph','','检查是否使用同一组代表。'),
 ('素数|整除|赋值|素因子','prime','','先核对数域和素性。'),
 ('周期|迭代','period','','分清函数周期与轨道周期。'),
 ('矩阵|置换','matrix','','核对系数与维度。'),
 ('同余|模运算','mod','','模数必须一致。'),
 ('网格|多项式','grid','','核对系数。'),
 ('和集','additive','','检查模数与基数。')]
FAV={'count':'Finite.injective_iff_bijective Finite.surjective_iff_bijective'}
@functools.lru_cache(maxsize=2)
def load(digest):
 b=(BASE/'index.json').read_bytes()
 if hashlib.sha256(b).hexdigest()!=digest:raise ValueError('外部索引摘要不符')
 data=json.loads(b)
 if data['format']!=1:raise ValueError('外部索引格式不支持')
 return data
def search(q='',study=None,mode='',limit=8,offset=0,brief=False):
 digest=(BASE/'index.sha256').read_text('ascii').strip()
 data=load(digest)
 extra=None;warning=''
 try:extra=pack(BASE,digest)
 except (OSError,ValueError,KeyError,TypeError) as err:
  warning=' 扩展包暂停使用，保留原索引。'+str(err)[:70]
 if mode not in ('','all',*data['counts']):raise ValueError('筛选用 lean / method')
 q=q.strip()[:256]
 scope,_,term=q.partition(' ')
 narrow=scope in ('扩展','试算','新增')
 if narrow:q=term.strip()
 key=q.casefold()
 title=(study or {}).get('title','')
 priority=suggestions(extra,q,title) if extra else []
 s=title or q
 rule=next((r for r in RULES if re.search(r[0],s,re.I)),None)
 if title and not rule:rule=next((r for r in RULES if re.search(r[0],study.get('summary') or '',re.I)),None)
 topics=rule[1].split() if rule else []
 pref=rule[2].split() if rule else []
 note=rule[3] if rule else '仅关键词定位。'
 hint=['L/'+n for t in topics for n in FAV.get(t,'').split()]
 rows=[]
 additions=extra['cards'] if extra else []
 for x in additions if narrow else data['cards']+additions:
  if narrow and scope=='试算' and x['kind']!='method':continue
  if mode and mode!='all' and x['kind']!=mode:continue
  k=x['id']; t=x['topic']; label=x['title'].casefold()
  exact=key in (k.casefold(),label)
  direct=0
  if not title and key:
   if exact:direct=500
   elif key in label or key in k.casefold():direct=240
   elif key in (x.get('module','')+' '+x['body']+' '+x['source']).casefold():direct=160
   elif x.get('edition') and key in x.get('keywords','').casefold():direct=150
  ref=x.get('parent',k) if x['kind']=='method' else k
  if ref in priority and not direct:
   direct=(110 if title or pref else 148)-priority.index(ref)*6
   if x['kind']=='method':direct-=18
  if key and not direct and (narrow or priority and not title and not pref and q!='互异代表'):continue
  if (title or key) and not direct and t not in topics:continue
  score=direct+(30-topics.index(t)*3 if t in topics and ref not in priority else 0)
  if ref in priority and direct<160 and x['kind']=='lean':score+=15
  if not narrow and not exact and (q=='互异代表' or pref) and k in (pref or hint)[:1]:score+=65
  if k in pref:score+=100-pref.index(k)*8
  elif k in hint:score+=(72 if 'packing' in topics or 'gallai' in topics else 90)-hint.index(k)*6
  else:score+=dict(paper=20,method=14,lean=2,case=1,project=0)[x['kind']]
  if x.get('edition') and not (title or key):
   score+=90 if x['kind']=='method' else 48 if x.get('trial') else 8
  if x.get('parent') in pref:score+=24
  rows.append((-score,k,x))
 rows.sort()
 offset=max(0,int(offset));limit=max(0,min(200,int(limit)))
 out=[]
 for _,_,x in rows[offset:offset+limit]:
  if brief:out.append({k:x[k] for k in ('id','title','status')})
  else:
   src=extra['sources'][x['source']] if extra and x['source'] in extra['sources'] else data['sources'][x['source']]
   result=dict(x,origin={k:v for k,v in src.items() if k!='files'})
   if x.get('recipe'):
    m=extra['by_id'][x['recipe']]
    result.update(demo=m['demo'],requires=m['requires'],guide=m['body'])
   out.append(deepcopy(result))
 return dict(index=digest[:12],extension=PIN[:12] if extra else None,study=title,total=len(rows),offset=offset,results=out,
             notice='独立外部索引，仅供核对。'+note+warning)
def preview(q,study,limit=3):
 try:
  result=search(q,study,limit=min(3,limit),brief=True)
  if result['results']:return result
 except (OSError,ValueError,KeyError,TypeError) as e:
  return dict(notice='外部模块未加载，原库仍可用。'+str(e)[:80],results=[])
