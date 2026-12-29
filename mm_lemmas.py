"""Local conjecture generation over explicit finite, typed problems. No evaluated code in inputs."""
import json, re, hashlib
from pathlib import Path
from itertools import combinations,product
from math import gcd
if __package__:
    from .proofpaths import ROOT,sha,solve
    from .mm_template import PATTERNS,bind
else:
    from proofpaths import ROOT,sha,solve
    from mm_template import PATTERNS,bind
TOKEN=re.compile(r'[\w.]{1,72}\Z')
LIMIT=5000000
def require(b,message):
    if not b:raise ValueError(message)
def names(xs,cap=10):
    require(isinstance(xs,list) and 0<len(xs)<=cap and all(isinstance(x,str) and TOKEN.fullmatch(x) for x in xs)
            and len(set(xs))==len(xs),'标识须各不相同，只用文字、数字、点或下划线')
def frozen(p):
    return json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')
def rows(p):
    allow={'mode','names','train','hold','width','bound','conclusion','context'}
    require(set(p)<=allow,'未知的样本参数')
    ns=p.get('names');names(ns)
    fit=p.get('train');test=p.get('hold',[])
    require(isinstance(fit,list) and isinstance(test,list) and fit and len(fit)+len(test)<=4096,'训练样本不能为空，总样本数至多 4096')
    for r in fit+test:
        require(isinstance(r,list) and len(r)==len(ns) and all(type(v)==int and abs(v)<=10**12 for v in r),'样本须为等长整数行')
    k=p.get('width',min(4,len(ns)));b=p.get('bound',2)
    require(type(k)==int and type(b)==int and 1<=k<=min(len(ns),6) and 1<=b<=5,'宽度或系数超界')
    return ns,fit,test,k,b

def equations(p):
    ns,fit,test,k,b=rows(p)
    out=[];fail=[];checked=discard=ops=0
    for l in range(1,k+1):
        for idx in combinations(range(len(ns)),l):
            for cs in product(range(1,b+1),*([tuple(i for i in range(-b,b+1) if i)]*(l-1))):
                if gcd(*cs)>1:continue
                checked+=1
                require(checked<=50000,'搜索过宽，请限制宽度或系数')
                terms={ns[i]:c for i,c in zip(idx,cs)}
                for label,sample in [('train',fit),('hold',test)]:
                    bad=next((j for j,r in enumerate(sample) if sum(r[i]*c for i,c in zip(idx,cs))),None)
                    ops+=len(sample) if bad is None else bad+1
                    require(ops<=LIMIT,'请减少样本或参数')
                    if bad is not None:
                        if label=='hold':discard+=1
                        if len(fail)<8 or (label=='hold' and len(fail)<30):
                            fail.append(dict(terms=terms,set=label,index=bad,witness=sample[bad]))
                        break
                else:out.append(dict(terms=terms,equals=0))
    return dict(tested=checked,rejected=checked-len(out),removed_on_hold=discard,kept=len(out),candidates=out[:64],counterexamples=fail)
def guards(p):
    """Minimal positive feature sets hitting every negative example. Require real support."""
    ns,fit,test,k,b=rows(p);target=p.get('conclusion')
    require(target in ns and all(x in (0,1) for r in fit+test for x in r),'结论须是列名，谓词样本限 0 或 1')
    y=ns.index(target);idx=[j for j in range(len(ns)) if j!=y]
    require({row[y] for row in fit}=={0,1},'须同时提供正例和反例')
    kept=[];fail=[];checked=empty=discard=0
    for l in range(1,min(k,len(idx))+1):
        for spec in combinations(idx,l):
            if any(set(v)<=set(spec) for v,_ in kept):continue
            checked+=1
            for tag,rs in [('train',fit),('hold',test)]:
                good=[j for j,r in enumerate(rs) if all(r[i] for i in spec)]
                if tag=='train':
                    support=len(good)
                    if not support:empty+=1;break
                bad=next((j for j in good if not rs[j][y]),None)
                if bad is not None:
                    discard+=int(tag=='hold')
                    if len(fail)<24:fail.append(dict(needs=[ns[i] for i in spec],set=tag,index=bad,witness=rs[bad]))
                    break
            else:kept.append((spec,dict(needs=[ns[i] for i in spec],out=target,training_support=support,hold_support=len(good))))
    return dict(tested=checked,empty=empty,removed_on_hold=discard,kept=len(kept),candidates=[v for _,v in kept][:64],counterexamples=fail)

def bridges(p,root,index=None):
    """Conjunctive backward reasoning with substitutions, common witness and independent blockers."""
    require(set(p)<={'mode','goals','given','context','types','owners','rules','blocked','same'},'未知的推导参数')
    ts=p.get('types');owners=p.get('owners',{});shared=p.get('same',[])
    require(isinstance(ts,dict) and isinstance(owners,dict) and isinstance(shared,list),'需要声明类型表')
    names(list(ts),128)
    require(all(isinstance(t,str) and TOKEN.fullmatch(t) for t in ts.values()),'错误类型标识')
    require(all(i in ts and isinstance(v,str) and TOKEN.fullmatch(v) for i,v in owners.items()),'见证所有者缺失')
    for group in shared:
        names(group,32)
        require(all(i in owners for i in group) and len({owners[i] for i in group})==1,'拒绝合并不同存在见证')
    schemas={'finite':['Type'],'prime':['Nat'],'mod':['Nat']*3,'dvd_pow':['Nat']*3,
      'reduce_nat':['NatFun','Nat'],'periodic_nat':['NatFun','Nat'],'pow_mod':['Nat']*4,
      **{k:['Nat']*2 for k in ['eq_nat','dvd']},
      **{k:['Set','Set'] for k in ['finsets','subset','card_le']},**{k:['Set','Map'] for k in ['image_le','image_defined']}}
    def check(s):
        require(isinstance(s,str) and len(s)<=250,'需要短原子式')
        a=s.split(' ');k,v=a[0],a[1:]
        require(TOKEN.fullmatch(k) and 1<=len(v)<=6 and all(x in ts for x in v),'未声明的常量或参数数量错误')
        ty=[ts[x] for x in v]
        if k.startswith('ext.'):require(k in schemas,'扩展谓词不存在，请核对试算卡中的名称')
        if k in ['endo','bij','inj','surj','left_inverse','right_inverse']:
            require(ty==['Type','Endo.'+v[0]],'自映射的作用域不相符')
        else:require(ty==schemas.setdefault(k,ty),'谓词签名不一致')
        return s
    explicit=p.get('rules',[]);facts=p.get('given',[]);targets=p.get('goals');block=p.get('blocked',[])
    require(all(isinstance(x,list) for x in [explicit,facts,targets,block]) and 0<len(targets)<=6 and len(explicit)<=32 and len(facts)+len(block)<=128,'请拆小目标或规则')
    extra=[]
    if any(isinstance(x,str) and x.startswith('ext.') for x in [*facts,*targets,*block]) or (
            explicit and '"ext.' in json.dumps(explicit,ensure_ascii=False)):
        if __package__:
            from .mm_pack import logic
        else:
            from mm_pack import logic
        types,extra=logic(root)
        schemas.update(types)
    for x in [*facts,*targets,*block]:check(x)
    require(not set(facts)&set(block),'前提互相冲突')
    if index is None:
        cfg=json.loads((root/'proofpaths.json').read_bytes())
        require(sha(root/'index.json')==cfg['index'],'模块版本有变化')
        refs={x['id']:x for x in json.loads((root/'index.json').read_bytes())['cards']}
    else:
        refs=index
    # A synthetic joint conclusion forces every obligation to be covered by one proof plan.
    rr=[dict(needs=targets,out='@',source='AND')];todo=list(targets);seen=set()
    for row in explicit:
        require(isinstance(row,dict) and set(row)=={'out','needs'} and isinstance(row['needs'],list) and 0<len(row['needs'])<=6,'本地规则须给出结论与非空前提')
        rr.append(dict(out=check(row['out']),needs=[check(x) for x in row['needs']],source='用户条件，待证明'))
    while todo:
        g=todo.pop()
        if g in seen or g in block:continue
        seen.add(g)
        if g in facts:continue
        for head,body,card in extra:
            sub=bind(head,g,{})
            if sub is None:continue
            needs=[check(' '.join(sub.get(x,x) for x in f.split())) for f in body]
            rr.append(dict(out=g,needs=needs,source=card['id'],inst=sub,signature=card['body'],
                           scope=card['scope'],level=card['status'],url=card['url']))
        for head,body,ref in PATTERNS:
            sub=bind(head,g,{})
            if sub is None:continue
            envs=[sub]
            for f in body:
                if any(t.startswith('?') and t not in sub for t in f.split()):
                    envs=[b for env in envs for a in facts if (b:=bind(f,a,env)) is not None]
            for env in envs:
                needs=[check(' '.join(env.get(x,x) for x in f.split())) for f in body]
                x=refs.get('L/'+ref)
                require(x or ref in ('Function.LeftInverse.injective','Function.RightInverse.surjective'),'引用丢失')
                rule=dict(out=g,needs=needs,source=ref,inst=env,signature=x['body'] if x else 'Lean core')
                if rule not in rr:rr.append(rule)
        todo.extend(t for row in rr if row['out']==g for t in row['needs'])
        require(len(rr)<=256 and len(seen)<=128,'规则展开超限')
    # Bound the proof tree before materialising any cross product, including cyclic inputs.
    calls=0
    def cost(a,path):
        nonlocal calls
        calls+=1
        require(calls<=10000 and len(path)<40,'规则过深或重复')
        if a in facts or a in block:return 1
        if a in path:return 0
        links=[x for x in rr if x['out']==a]
        n=0
        for row in links:
            m=1
            for t in row['needs']:
                m*=cost(t,path|{a})
                require(m<=1024,'候选乘积过大')
            n+=m
            require(n<=1024,'候选过多')
        return n if links else 1
    cost('@',set())
    routes=solve(dict(goal='@',given=facts,blocked={k:'已阻断' for k in block},rules=rr))
    for row in routes:row['steps']=[x for x in reversed(row['steps']) if x['out']!='@']
    answer=dict(goals=targets,kept=len(routes),candidates=routes[:24],counterexamples=[],cyclic_or_infeasible=not routes)
    if index is not None:
        answer['expanded']=rr[1:]
    return answer
def discover(p,root):
    """Attempt sufficient guards for each live leaf. Evidence columns are ground atoms, never Python."""
    require(set(p)=={'context','mode','logic','observations'},'组合模式须同时提交逻辑和观测')
    logic=p['logic'];data=p['observations']
    require(isinstance(logic,dict) and isinstance(data,dict) and set(data)<={'atoms','train','hold','width'},'组合参数错误')
    block=logic.get('blocked',[]);atoms=data['atoms']
    require(isinstance(atoms,list) and 1<len(atoms)<=10 and len(set(atoms))==len(atoms),'需 2 到 10 个不同的观测列')
    base=bridges(dict(logic,mode='bridges',context=p['context']),root)
    # Validate every column in exactly the same sort environment, including irrelevant features.
    bridges(dict(logic,mode='bridges',context=p['context'],given=list(logic.get('given',[]))+[a for a in atoms if a not in block]),root)
    rejected=[];offers={};plans=[]
    for branch in base['candidates']:
        if branch['blocked']:continue
        ancestors=set(logic['goals'])|{x['out'] for x in branch['steps']}|set(block)
        for goal in branch['missing']:
            if goal not in atoms:continue
            ids=[j for j,x in enumerate(atoms) if x==goal or (x not in ancestors and x not in branch['missing'])]
            labels=['v'+str(i) for i in ids];ix=dict(zip(labels,[atoms[i] for i in ids]))
            def project(rows):
                require(isinstance(rows,list) and all(isinstance(r,list) and len(r)==len(atoms) for r in rows),'行与观测列不符')
                return [[r[i] for i in ids] for r in rows]
            g=guards(dict(names=labels,train=project(data['train']),hold=project(data.get('hold',[])),
                conclusion='v'+str(atoms.index(goal)),width=min(len(ids),data.get('width',3))))
            for no in g['counterexamples']:
                rejected.append(dict(target=goal,conditions=[ix[t] for t in no['needs']],split=no['set'],row=no['index'],values=dict(zip(ix.values(),no['witness']))))
            for opt in g['candidates']:
                needed=sorted(ix[t] for t in opt['needs'])
                offered=dict(out=goal,needs=needed,training=opt['training_support'],hold=opt['hold_support'])
                offers[(goal,tuple(needed))]=offered
    for rule in list(offers.values())[:32]:
        alt=dict(logic,mode='bridges',context=p['context'])
        alt['rules']=[*alt.get('rules',[]),dict(out=rule['out'],needs=rule['needs'])]
        if len(alt['rules'])>32:break
        test=bridges(alt,root)
        route=next((r for r in test['candidates'] if not r['blocked'] and any(t['out']==rule['out'] and t['needs']==rule['needs'] for t in r['steps'])),None)
        if route is not None:plans.append(dict(bridge=rule,remaining=route['missing'],steps=route['steps']))
    return dict(leaves=[r['missing'] for r in base['candidates'] if not r['blocked']],kept=len(plans),candidates=plans,counterexamples=rejected[:48])

def synthesize(p,root=ROOT):
    require(isinstance(p,dict) and len(frozen(p))<400000,'请求格式或大小错误')
    mode=p.get('mode');ctx=p.get('context')
    require(isinstance(ctx,str) and 0<len(ctx)<=240,'必须交代论域、量词与见证')
    if mode=='bridges':ans=bridges(p,root)
    elif mode=='joint':
        if __package__:
            from .proof_match import joint
        else:
            from proof_match import joint
        ans=joint(p,root)
    elif mode=='discover':ans=discover(p,root)
    elif mode=='linear':ans=equations(p)
    elif mode=='guards':ans=guards(p)
    else:raise ValueError('未知模式')
    return dict(mode=mode,context=ctx,digest=hashlib.sha256(frozen(p)).hexdigest(),**ans,
                status='候选，未证明。类型按输入声明核对，形式化和样本外适用性待验。')
def catalogue(q='',compact=False,root=ROOT):
    data=json.loads((root/'experiments.json').read_bytes())
    term=q.strip().casefold()
    items=[c for c in data if not term or term in (c['id'].casefold(),c['study'].casefold()) or term in c['goal'].casefold()]
    if compact:
        items=[{k:c[k] for k in ['id','study','goal','review','advance','open','record']} for c in items]
    return dict(total=len(items),results=items,notice='教学示例，仅检验已输入的条件。')
def hint(q):
    try:return catalogue(q,True)['results']
    except (OSError,KeyError,ValueError,TypeError):return []
if __name__=='__main__':
    import sys
    arg=sys.argv[1] if len(sys.argv)>1 else ''
    out=synthesize(json.loads(sys.stdin.buffer.read())) if arg=='-' else catalogue(arg)
    print(json.dumps(out,ensure_ascii=False,indent=1))
