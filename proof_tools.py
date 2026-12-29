"""Study-level review and discovery of proof interfaces in an immutable snapshot.

No network, filesystem traversal or execution of archived material. The optional
on-build cache contains locators, never review decisions, chat or trial data.
"""
import hashlib
import json
import re
import sqlite3
import zlib
from collections import Counter,defaultdict
from pathlib import Path

if __package__:
    from .proof_text import scan, uncomment
    from .method_view import digest, check, edition
else:
    from proof_text import scan, uncomment
    from method_view import digest, check, edition

REVIEW = 'proof-review-v1.json'
FORMAT = 1
LABEL = dict(proof='证明入口',review='复核引理',paper='纸笔推导',finite='有限复算',
             audit='审查或修订',candidate='候选备忘',design='资料隔离',auto='自动提炼待核',
             stale='原件变化待核',lean='声明待核')
NOTICE = ('一项研究可有多个入口。逐项记录核对原件与指定证明段，不代替重新编译、语义等价检查或优先权调查。'
          '自动候选只供复核。声明中的局部变量、类型类和定义须回到所在文件。后续与同文副本不计为证明使用。')
ISOLATED = set()
SENSITIVE = re.compile(r'冻结评测|冻结样本|隐藏题|原始对话|盲评样本|原始聊天|答案表|holdout|answer[_ -]?key|benchmark[/\\]|[/\\]trials?[/\\]',re.I)
RISK = re.compile(r'(?<![\w.])(sorry|admit|sorryAx|native_decide|axiom|unsafe)(?!\w)')
USEFUL = re.compile(r'transfer|reduc|criterion|propagat|_iff|equiv|extend|extract|budget|repair|exchange|classif|bound|obstruc|cover|window|merge|common|closure|exact|lift|force|separat|sharp|supply|barrier|joint|sum_',re.I)
BOILER = re.compile(r'^(main|step|aux|ok|inst.*|check|example|test|mem|cases|go|start|rfl)(?:_?\d+)?$',re.I)
PRIVATE = re.compile(r'^(?:@\[[^\]]*\]\s*)?(?:private|local)\b')
SAFE_EXT = ('.md','.markdown','.tex','.txt','.lean')
ERRORS = (ValueError, TypeError, IndexError, KeyError, AttributeError, zlib.error, sqlite3.Error, UnicodeError)


def fname(path):
    return re.split(r'[/\\]',path)[-1]


def hidden(k, d):
    return k in ISOLATED or bool(SENSITIVE.search(d.get('title','')+' '+str(d.get('sources',[''])[0])))


def read_lines(db, study, sha):
    row = db.execute('select f.path,b.encoded from files f join blobs b on b.digest=f.digest '
                     'where f.study=? and f.digest=? order by f.path limit 1',(study,sha)).fetchone()
    check(row is not None and str(row[0]).lower().endswith(SAFE_EXT) and not SENSITIVE.search(row[0]),
          '此版本无可用文本原件')
    infl = zlib.decompressobj()
    data = infl.decompress(row[1], 16*1024**2)
    check(infl.eof and hashlib.sha256(data).hexdigest()==sha,'原件过大或摘要校验未通过')
    return fname(row[0]),data.decode('utf-8-sig','replace').splitlines()


def document(db, k, doc):
    f = doc['sources'][0]
    row = db.execute('select digest from files where study=? and path=?',(k,f)).fetchone()
    if not row or not f.lower().endswith(SAFE_EXT) or SENSITIVE.search(f):
        return None,[]
    return row[0],read_lines(db,k,row[0])[1]


def public(name, sig):
    return not PRIVATE.search(sig.strip()) and not re.search(r'(\._private\.|^_private\.|\.match_\d+)',name)


def statement(sig, name):
    """Separate explicit binders using bracket depth. Keep arrows/lets in the result."""
    start = re.search(r"\b(?:theorem|lemma)\s+(?:«[^»]+»|[\w'.\u0080-\uffff]+)",sig)
    if not start:
        return '',sig
    x=sig[start.end():].lstrip()
    stack=[]
    for i,ch in enumerate(x):
        if ch in '([{⦃':stack.append(ch)
        elif ch in ')]}⦄' and stack:stack.pop()
        elif ch==':' and not stack and x[i:i+2]!=':=':
            return x[:i].strip(),x[i+1:].strip()
    return '',sig


def inspect_entry(db,k,pick,cache):
    sha,line,name,code=pick
    found=db.execute('select 1 from decls d join files f using(study,path) '
        "where d.study=? and f.digest=? and d.line=? and d.qualified=? and d.code_hash=? and d.kind in ('lemma','theorem')",
        (k,sha,line,name,code)).fetchone()
    check(found,'声明位置或摘要变化')
    if (k,sha) not in cache:
        file,lines=read_lines(db,k,sha)
        spans={(i,n): (kind,sig,h,proof,end) for i,kind,short,n,sig,h,proof,end in scan('\n'.join(lines))}
        cache[k,sha]=file,lines,spans,list(uncomment(lines))
    file,lines,spans,cleaned=cache[k,sha]
    check((line,name) in spans,'无法重建原声明')
    kind,sig,h,proof,end=spans[line,name]
    check(code==h and public(name,sig) and proof.strip(),'源码校验失败、非公开声明或证明体为空')
    req,gives=statement(sig,name)
    while end>line and not cleaned[end-1].strip():
        end-=1
    proof_snippet='\n'.join(l.rstrip() for l in proof.strip().splitlines()[:10])[:850]
    return dict(study=k,file=file,sha=sha,line=line,end=end,lean=name,code_hash=h,
                declaration=kind,signature=sig,binders=req,result=gives,proof=proof_snippet,
                proof_chars=len(proof.strip()),risks=sorted(set(RISK.findall(proof))),
                validation='file_and_declaration_hash',excerpt_only=len(proof.strip())>len(proof_snippet))


def auto_picks(db,k,doc):
    """Rank source-linked declarations; a filename or spelling match is not a proof."""
    if hidden(k,doc):
        return []
    _,lines=document(db,k,doc)
    source='\n'.join(lines)[:180000]
    text=source+' '+doc.get('verification','')+' '+doc.get('summary','')
    names=Counter(re.findall(r"[A-Za-z_][\w'.]*",text))
    marks=set((f.casefold(),int(n)) for f,n in re.findall(r'([^/\\()\s]+\.lean)#L(\d+)',text,re.I))
    refs=Counter(f.casefold() for f in re.findall(r'([^/\\()\s]+\.lean)\b',text,re.I))
    claims={r['name'].split('.')[-1] for r in doc.get('main_claims',[]) if isinstance(r,dict) and isinstance(r.get('name'),str)}
    pool=[]
    for q,n,i,p,h,sha,sig in db.execute(
            'select d.qualified,d.name,d.line,d.path,d.code_hash,f.digest,d.signature from decls d '
            "join files f using(study,path) where d.study=? and d.kind in ('theorem','lemma')",(k,)):
        if not public(q,sig) or SENSITIVE.search(p) or RISK.search(sig):
            continue
        f=fname(p).casefold()
        short=n.split('.')[-1]
        score=0
        score+=60*((f,i) in marks)+24*(short in claims)
        score+=min(30,12*names[q] if '.' in q else 0)+min(15,5*names[short])
        score+=min(9,3*refs[f])+4*bool(USEFUL.search(short))
        score+=min(4,len(sig)//90)+min(4,sig.count('→')+sig.count('∀')+sig.count('↔'))
        score-=18*bool(BOILER.match(short))+9*bool(re.search('audit|replay|^test|runner|example',f))
        pool.append((-score,q,h,i,sha))
    picks=[]
    seen=set()
    cache={}
    for _,q,h,i,sha in sorted(pool)[:45]:
        if q in seen:continue
        try:
            item=inspect_entry(db,k,[sha,i,q,h],cache)
        except ERRORS:
            continue
        if item['risks']:continue
        seen.add(q)
        picks.append([sha,i,q,h])
        if len(picks)==5:break
    return picks


def cache_record(db,doc):
    """Only called on a temporary MathAtlas build; old databases need no migration."""
    k=doc['id']
    try:
        picks=auto_picks(db,k,doc)
        db.execute('insert into proof_tool_picks values(?,?,?,?)',
                   (k,FORMAT,digest(doc),json.dumps(picks,ensure_ascii=False)))
    except ERRORS:
        # Query can still regenerate from that immutable record.
        return False
    return True


def candidate_refs(db,k,d):
    if db.execute("select 1 from sqlite_master where type='table' and name='proof_tool_picks'").fetchone():
        row=db.execute('select refs from proof_tool_picks where study=? and version=? and pin=?',
                       (k,FORMAT,digest(d))).fetchone()
        if row:
            refs=json.loads(row[0])
            check(isinstance(refs,list) and len(refs)<=5,'提炼索引无效')
            return refs,'snapshot'
    return auto_picks(db,k,d),'on_read'


def line_witness(k,file,h,lines,n):
    check(h and type(n) is int and 1<=n<=len(lines) and lines[n-1].strip(),'文稿定位缺失')
    return dict(study=k,file=file,sha=h,line=n,quote=lines[n-1].strip()[:500])


def prose_anchor(lines):
    best=None
    for i,raw in enumerate(lines[:3000],1):
        s=raw.strip()
        if len(s)<14 or len(s)>1500 or re.search(r'https?://|[A-Za-z]:[/\\]|密钥|密码|api[_ -]?key|token\s*=|隐藏题',s,re.I):
            continue
        score=4*bool(re.search('定理|引理|判据|theorem|lemma|proposition|充要条件',s,re.I))
        score+=3*bool(re.search('假设|给定|如果|^设|若|对于每|对任意|∀|assuming|suppose',s,re.I))
        score+=3*bool(re.search('则|当且仅当|推出|得到|所以|因此|↔|→|then|implies',s,re.I))
        score-=5*bool(re.search('猜想|未证明|待核|提问|是否|\\?|？',s))
        if best is None or best[0]<score:
            best=score,i
    return best[1] if best else None


def group_hint(d):
    title=d.get('title','')
    for group,expr in [('四环规避','四环|规避染色|四度宿主'),('半群与矩阵','半群|完全映射|矩阵|可逆层'),
                       ('减法博弈','减法|SG|胜负|单命中|双命中'),('数论与数位','素数|约数|近完全|分拆数|数位'),
                       ('距离图','距离图'),('逐片彩虹打包','逐片|团打包'),('彩虹图与配额','配额|彩虹|松链|挂臂|预算')]:
        if re.search(expr,title):return group
    return '其他'


def load_review(path,snapshot=None):
    if not path or not path.is_file():
        return {},None
    obj=edition(path,snapshot)
    check(obj['schema']==FORMAT and obj['digest']==digest(obj['rows']),'逐项核对包摘要异常')
    if snapshot and snapshot in obj.get('prior_snapshots',[]):
        return {},None
    return obj['rows'],obj['digest']


def text_of(obj):
    return json.dumps(obj,ensure_ascii=False).casefold()


def automatic(db,k,d):
    if hidden(k,d):
        return dict(study=k,kind='design',title='隔离资料',group='科研方法与审计',inputs='',output='',guard='跳过评测内容。')
    refs,origin=candidate_refs(db,k,d)
    h,lines=document(db,k,d)
    n=prose_anchor(lines)
    first=inspect_entry(db,k,refs[0],{}) if refs else None
    # Always separate original statements and inferred fragments.
    row=dict(study=k,kind='auto',group=group_hint(d),title=d['title'],
             inputs=(first or {}).get('binders') or '未单独拆出前提，请核对原文及定义。',
             output=(first or {}).get('result') or (lines[n-1].strip()[:500] if n else '缺少适合直接提取的原文句。'),
             guard=d.get('limits') or '原登记未列明限制。',main=h,origin=origin,additional=refs[1:])
    if first:
        row.update(pick=refs[0],title=first['lean']+' · '+d['title'])
    elif n:
        clause=re.search(r'(?:若|如果|假如|假设)(.{2,210}?)[，,]\s*(?:则|那么)(.{2,240}?)(?:。|$)',lines[n-1])
        if clause:
            row.update(inputs=clause[1].strip(),output=clause[2].strip())
    if n:row['paper_line']=n
    return row


class Tools:
    """Build an in-memory view from the caller's version. No database connection retained."""
    def __init__(self,db,path,book,snapshot=None):
        self.book=book
        self.cards={}
        self.issues=list(book.warnings)
        self.usage=defaultdict(list)
        self.next=defaultdict(dict)
        reviews,self.sha=load_review(path,snapshot)
        if db is None:
            return
        for k,doc in book.records.items():
            old=reviews.get(k)
            try:
                if old and old['pin']==digest(doc):
                    row=dict(old,origin='review')
                else:
                    row=automatic(db,k,doc)
                    if old:
                        self.issues.append(dict(study=k,reason='原登记已变动，旧提炼停用。'))
                self.cards[k]=row
            except ERRORS:
                self.cards[k]=self.unavailable(k)
                self.issues.append(dict(study=k,reason='提炼失败，核对原件或摘要。'))
        for step in book.steps:
            ends={step['source'],step['target']}
            if any(self.cards[s]['kind'] in ('design','stale') for s in ends):
                continue
            for s in ends:
                self.usage[s].append(step)
        for a,b,t,edge in book.edges:
            if self.cards[b]['kind']=='design':continue
            rec=book.records[b]
            self.next[a][b]=dict(study=b,kind=t,title=rec['title'],status=rec['status'],
                revision=bool(re.search('修订|替代|更正|纠错|撤回',rec['status']+rec['title'])),
                study_rev=book.revs.get(b))

    def unavailable(self,k):
        return dict(study=k,kind='stale',group='待复核',title='证据不匹配',inputs='',output='',
                    guard='请核对来源和版本。未列作可复用工具。')

    def expand(self,db,row,cache):
        row=dict(row)
        k=row['study']
        d=self.book.records[k]
        if row['kind'] not in ('stale','design'):
            row.update(reported_title=d['title'],scope=d['limits'],reported_status=d['status'],
                       verification=d['verification'],summary=d['summary'],study_rev=self.book.revs.get(k))
            row['cases']=[e for e in self.book.cases.values() if e['study']==k]
            row['followups']=list(self.next[k].values())
            row['methods']=[c['id'] for c in self.book.cards.values() if k in self.book.keys(c)]
            if 'pick' in row:
                row['entry']=inspect_entry(db,k,row.pop('pick'),cache)
                if row['entry']['risks'] and row['kind'] in ('proof','review'):
                    raise ValueError('需复核证明体中的特殊标记')
                e=row['entry']
                e['same_source']=[s for s, in db.execute(
                    'select distinct study from decls where code_hash=? and qualified=? and study<>? order by study',
                    (e['code_hash'],e['lean'],k)) if s in self.cards and self.cards[s]['kind'] not in ('audit','design','stale')]
            if 'paper_line' in row:
                h,lines=document(db,k,d)
                check(h==row.get('main'),'文稿摘要变化')
                row['passage']=line_witness(k,fname(d['sources'][0]),h,lines,row['paper_line'])
            row['checked_entries']=[]
            for extra in row.pop('checked',[]):
                e=inspect_entry(db,k,extra['pick'],cache)
                check(not e['risks'],'附加入口需复核')
                row['checked_entries'].append(dict(e,purpose=extra['purpose']))
            row['additional_entries']=[inspect_entry(db,k,p,cache) for p in row.pop('additional',[])]
            entries=[row['entry']] if row.get('entry') else []
            entries.extend(row['checked_entries'])
            row['steps']=[]
            for s in self.usage.get(k,[]):
                is_tool = k==s['source'] and any(e['lean']==s['tool'] and e['sha']==s['source_ref']['sha']
                                                   and e['line']==s['source_ref']['line'] for e in entries)
                is_caller = k==s['target'] and any(e['lean']==s['caller'] and e['sha']==s['site']['sha']
                                                   and e['line']==s['site']['caller_line'] for e in entries)
                if row['kind']=='lean' and not (is_tool or is_caller):
                    continue
                row['steps'].append(dict(s,relation='tool' if is_tool else 'caller' if is_caller else 'study'))
        row['label']=LABEL[row['kind']]
        return row

    def lean(self, db, key, q):
        """Same qualified name AND same proof text hash collapse. No attribution inferred."""
        groups={}
        sql=("select d.study,d.qualified,d.signature,d.code_hash,d.line,f.digest from decls d join files f using(study,path) "
             "where d.kind in ('theorem','lemma') and (?='' or d.study=?) "
             "and (?='' or instr(lower(d.qualified),lower(?))>0 or instr(lower(d.signature),lower(?))>0) "
             "order by d.qualified,d.code_hash,d.study,d.path,d.line")
        for k,n,s,h,line,sha in db.execute(sql,(key,key,q,q,q)):
            if k not in self.cards or self.cards[k]['kind'] in ('stale','design','audit') or not public(n,s):
                continue
            if (n,h) not in groups:
                groups[n,h]=dict(study=k,kind='lean',title=n,group=self.cards[k]['group'],inputs='完整类型见入口',
                      output='按源码核对',guard='仅为声明检索，同文出现不代表目标证明调用。',pick=[sha,line,n,h],copies=[])
            if k not in groups[n,h]['copies']:groups[n,h]['copies'].append(k)
        rows=list(groups.values())
        if q:
            rows.sort(key=lambda r:(r['title'].casefold()!=q,r['title'].split('.')[-1].casefold()!=q,
                                   q not in r['title'].casefold()))
        return rows

    def page(self,db,key='',query='',mode='',limit=20,offset=0):
        check(all(isinstance(s,str) for s in (key,query,mode)) and mode in ('','all','linked','portable','steps',*LABEL)
              and 0<=limit<=200 and offset>=0,'工具查询参数无效')
        key=key.strip().upper()
        q=query.strip().casefold()
        if mode=='lean':
            items=self.lean(db,key,q) if db is not None else []
        else:
            scope={key}
            if mode=='linked':
                check(key,'请给出研究编号')
                scope.update(a if b==key else b for a,b,t,_ in self.book.edges if t=='定理演化' and key in (a,b))
            items=[]
            for sid,row in self.cards.items():
                if key and sid not in scope:continue
                if mode=='portable' and 'portable' not in row:continue
                if mode=='steps' and not self.usage.get(sid):continue
                if mode not in ('','all','linked','portable','steps',row['kind']):continue
                if q and q not in text_of([row,self.book.records[sid]['title'] if row['kind']!='design' else '',
                                           self.usage.get(sid,[]) if mode=='steps' else []]):continue
                items.append(row)
            if key:items.sort(key=lambda row:row['study']!=key)
        cache={}
        issues=list(self.issues)
        results=[]
        for row in items[offset:offset+limit]:
            try:
                result=self.expand(db,row,cache)
                if key==row['study'] and row['kind'] in ('proof','review'):
                    try:
                        refs,_=candidate_refs(db,key,self.book.records[key])
                        checked={e['code_hash'] for e in result['checked_entries']}|{row['pick'][3]}
                        result['additional_entries']=[inspect_entry(db,key,p,cache) for p in refs
                              if p[3] not in checked][:4]
                    except ERRORS:
                        issues.append(dict(study=key,reason='附加声明暂不可用。'))
                results.append(result)
            except ERRORS:
                issues.append(dict(study=row['study'],reason='归档原件、声明或证明体校验失败。'))
                results.append(self.expand(db,self.unavailable(row['study']),cache))
        return dict(total=len(items),offset=offset,results=results,warnings=issues,review_sha=self.sha,
                    counts=dict(Counter(c['kind'] for c in items)),coverage=dict(Counter(c['kind'] for c in self.cards.values())),
                    notice=NOTICE)
