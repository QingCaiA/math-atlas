"""Ground typed witness slots once for the entire derivation. All claims are conditional."""
from itertools import product
from math import prod
import json
if __package__:
    from .mm_lemmas import bridges, require, TOKEN, names
    from .proofpaths import ROOT, sha
else:
    from mm_lemmas import bridges, require, TOKEN, names
    from proofpaths import ROOT, sha


def explain(path, goals, facts):
    """Distinguish leaves from derived premises and order tools before their callers."""
    direct = set(facts)
    failed = path['blocked']
    pending = path['missing']
    used = set(goals)
    for step in path['steps']:
        used.update(step['needs'])
    reached = used & direct
    steps, todo = [], list(path['steps'])
    def state(x):
        if x in failed: return 'blocked'
        if x in pending: return 'missing'
        if x in direct: return 'given'
        return 'derived' if x in reached else 'conditional'
    seen = reached | set(failed) | set(pending)
    while todo:
        step = next((s for s in todo if set(s['needs']) <= seen), None)
        require(step is not None, '循环路线，无法给出证明次序')
        todo.remove(step)
        seen.add(step['out'])
        if set(step['needs']) <= reached:
            reached.add(step['out'])
        steps.append(dict(step, conditions={x:state(x) for x in step['needs']},
                          state=state(step['out'])))
    return dict(path, steps=steps, satisfied=sorted(direct & used),
                derived=sorted(reached - direct), outcomes={x:state(x) for x in goals})


def joint(p, root=ROOT):
    """?x is a binder. Two different constants never unify by name of author or by type."""
    require(set(p) <= {'mode','context','goals','given','rules','types','slots','same','blocked'},
            '联合试算只接受类型、见证槽、共享组、事实、目标、规则和阻断证据')
    ts, slots, same = p.get('types'), p.get('slots',{}), p.get('same',[])
    require(isinstance(ts,dict) and isinstance(slots,dict) and isinstance(same,list)
            and len(same)<=24, '须给出类型表和合法的见证约束')
    names(list(ts),128)
    if slots: names(list(slots),12)
    require(not set(slots)&set(ts) and all(isinstance(t,str) and TOKEN.fullmatch(t)
            for t in [*ts.values(),*slots.values()]), '常量和槽须分开声明，类型用短标识')
    goals, facts = p.get('goals'), p.get('given',[])
    blocked, rules = p.get('blocked',{}), p.get('rules',[])
    require(isinstance(goals,list) and 1<=len(goals)<=6 and isinstance(facts,list)
            and isinstance(blocked,dict) and len(facts)+len(blocked)<=128
            and isinstance(rules,list) and len(rules)<=32, '目标、事实、阻断表或规则格式不合要求')
    require(all(isinstance(v,str) and 0<len(v.strip())<=450 for v in blocked.values()),
            '每个受阻原子须给出具体原因或反例')
    groups = {k:k for k in slots}
    for group in same:
        names(group,12)
        require(len(group)>1 and all(k in slots for k in group)
                and len({slots[k] for k in group})==1, '共享槽不存在或类型不同')
        merge = {groups[k] for k in group}
        groups = {k:(groups[group[0]] if v in merge else v) for k,v in groups.items()}
    roots = sorted(set(groups.values()))
    options = [[x for x,t in ts.items() if t==slots[k]] for k in roots]
    require(all(options), '每种见证类型至少要有一个候选标识，可用新标识表示待构造对象')
    require(prod(map(len,options))<=64, '联合赋值超过 64 组，请缩小候选范围')
    refs = {k:[] for k in slots}
    def atoms(s, ground=False):
        require(isinstance(s,str) and len(s)<=250, '原子式不是短文本')
        items=s.split(' ')
        require(TOKEN.fullmatch(items[0]) and 2<=len(items)<=7, '谓词名或元数无效')
        for t in items[1:]:
            if t.startswith('?') and t[1:] in slots and not ground:
                refs[t[1:]].append(s)
            else:
                require(t in ts, '事实及反例必须绑定具体对象，目标变量须声明')
        return items
    for x in [*facts,*blocked]: atoms(x,True)
    targets=[atoms(x) for x in goals]
    local=[]
    for r in rules:
        require(isinstance(r,dict) and set(r) in ({'out','needs'},{'out','needs','source'})
                and isinstance(r['needs'],list) and 1<=len(r['needs'])<=6, '本地引理须有结论和前提')
        label=r.get('source','输入规则')
        require(isinstance(label,str) and 0<len(label)<=128,'来源标注超限')
        local.append((atoms(r['out']),[atoms(x) for x in r['needs']],label))
    require(all(refs.values()), '存在未使用的见证槽')
    cfg=json.loads((root/'proofpaths.json').read_bytes())
    require(sha(root/'index.json')==cfg['index'], '引用模块版本变化')
    index={x['id']:x for x in json.loads((root/'index.json').read_bytes())['cards']}
    found, singles, cycles = [], [set() for _ in goals], []
    count=0
    for selection in product(*options):
        choice=dict(zip(roots,selection))
        env={k:choice[v] for k,v in groups.items()}
        def ground(words):
            return ' '.join(env[t[1:]] if t.startswith('?') else t for t in words)
        tg=[ground(x) for x in targets]
        rr=[dict(out=ground(o), needs=[ground(x) for x in ns]) for o,ns,_ in local]
        question=dict(types=ts,goals=tg,given=facts,blocked=list(blocked),rules=rr)
        ans=bridges(question,root,index=index)
        count+=ans['kept']
        # Independent reachability is informational only. It cannot discharge the conjunction.
        known=set(facts)
        for _ in range(len(ans['expanded'])+1):
            more={s['out'] for s in ans['expanded'] if s['out'] not in blocked
                  and set(s['needs'])<=known} - known
            if not more: break
            known.update(more)
        for j,t in enumerate(tg):
            if t in known: singles[j].add(selection)
        if not ans['kept']: cycles.append(env)
        for route in ans['candidates']:
            route['blocked']={k:blocked[k] for k in route['blocked']}
            for step in route['steps']:
                if step['source']=='用户条件，待证明':
                    step['reference']=[local[i][2] for i,r in enumerate(rr)
                        if r['out']==step['out'] and r['needs']==step['needs']]
            row=explain(route,tg,facts)
            row.update(binding=env,complete=not row['missing'] and not row['blocked'])
            found.append(row)
    found.sort(key=lambda r:(len(r['blocked']),len(r['missing']),len(r['steps'])))
    def bindings(choices):
        return [{k:sel[roots.index(v)] for k,v in groups.items()} for sel in sorted(choices)]
    intersection=set.intersection(*singles)
    reachable=[s for s in singles if s]
    conflict=len(reachable)>1 and not set.intersection(*reachable)
    return dict(goals=goals,groups=[dict(slots=[k for k,v in groups.items() if v==root_key],
        type=slots[root_key],candidates=opts,uses=sorted({s for k,v in groups.items()
        if v==root_key for s in refs[k]})) for root_key,opts in zip(roots,options)],
        independent=[dict(goal=g,bindings=bindings(ss)) for g,ss in zip(goals,singles)],
        joint_bindings=bindings(intersection),witness_conflict=conflict,
        diagnosis=('分别可达的目标之间没有共同赋值。需补联合构造或同一性证据。' if conflict else
                   '存在共同赋值，仍须核对引用和前提。' if intersection else
                   '当前输入未闭合，不排除其他见证。'),
        cyclic=cycles,kept=count,truncated=count>24,candidates=found[:24],
        counterexamples=[dict(atom=k,reason=v) for k,v in blocked.items()])


def dispatch(q='', scope=None, compact=False):
    if __package__:
        from .proofpaths import query
        from .mm_lemmas import synthesize
        from .mm_template import match
    else:
        from proofpaths import query
        from mm_lemmas import synthesize
        from mm_template import match
    if isinstance(scope,dict) and scope.get('mode')=='joint':
        return synthesize(scope)
    if isinstance(scope,dict) and set(scope)=={'goal','given'}:
        out=match(scope)
        out['paths']=[explain(x,[scope['goal']],scope['given']) for x in out['paths']]
        return out
    require(scope is None or (isinstance(scope,dict) and bool(q.strip())),
            '重设已知条件时请指定一个目标')
    return query(q,compact,control=scope)


def brief(result):
    for x in result.get('results', [result]):
        if x.get('kind')=='application' or result.get('mode')=='boundaries':
            if __package__:
                from .premise_audit import compact
            else:
                from premise_audit import compact
            compact(x)
            continue
        if result.get('mode')=='effects':
            for field in ('provider','original'):
                s=x[field]
                if field=='provider' and 'audit' not in x:x['provider_inputs']=s['inputs']
                x[field]=dict(tool=s['tool'],method=s['method'],source=s['source'],file=s['site']['file'],
                              line=s['site']['line'],end=s['end'])
            x['case_ids']=[c['id'] for c in x['cases']]
            for k in ('target_signature','guard','parameters'):
                x.pop(k,None)
        for k in ('routes','given','control','sources','scope','cases','signature','reported_status'):
            x.pop(k,None)
        if 'steps' in x:
            x['steps']=[dict(tool=s['tool'],source=s['source'],target=s['target'],
                           line=s['site']['line'],body=bool(s['body_check']),at_entry=s['at_entry'])
                        for s in x['steps']]
        if 'items' in x:
            x['items']=[{k:v for k,v in s.items() if k in ('tool','caller','reason','method')} for s in x['items']]
        plans=x.get('candidates',x.get('paths',[]))
        for p in plans if isinstance(plans,list) else []:
            p['steps']=[{k:v for k,v in s.items() if k in ('source','reference','out','state')} for s in p['steps']]
    return result
