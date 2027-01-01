"""Read-only projection of offline, term-checked applications and scoped boundaries.

No project paths, executable objects or proof search at query time. The catalogue
edition, archived files, declarations and reviewed steps must all agree.
"""
from collections import Counter, defaultdict
import re
if __package__:
    from .method_view import check, digest, SHA, string
    from .proof_calls import calls, identity, locate, matches
    from .proof_tools import ERRORS, read_lines
else:
    from method_view import check, digest, SHA, string
    from proof_calls import calls, identity, locate, matches
    from proof_tools import ERRORS, read_lines

NOTICE = ('逐次核对 Lean 证明实参。补齐、特化成立、转交或限制、展开定义后的输入分列。'
          '按消费位置、应用序号与形参去重，返回结论不计。跨登记可属同一题，局部补齐不表示目标少了同样多的假设。')
BOUNDARY = '只反驳所列范围内的推断。相关例不自动判定某个前提不成立。原件、行段或登记变化时停用。'
LABELS = {'built':'本步补齐','special':'特化后成立','kept':'保留或限制','expanded':'展开后输入'}


def lines_at(lines, lo, hi, first, last):
    check(type(lo) is int and type(hi) is int and first<=lo<=hi<=last and hi-lo<40,'行段越界')
    snippet='\n'.join(lines[lo-1:hi])
    check(snippet.strip(),'行段为空')
    return snippet


def boundary(db, tools, spec):
    c=tools.book.cases[spec['id']]
    k=c['study']
    check(k in tools.cards and tools.cards[k]['kind'] not in ('design','stale','audit')
          and digest(c)==spec['pin'] and c['sha']==spec['sha'],'反例版本不符')
    check(all(string(spec[x]) for x in ('blocks','preserves','lane')),'缺反例边界')
    f,lines=read_lines(db,k,c['sha'])
    quote=lines_at(lines,spec['line'],spec['end'],1,len(lines))
    check(digest(quote)==spec['quote_sha'],'反例行段变化')
    return dict(**spec,study=k,file=f,title=c['title'],scope=c['scope'],witness=c['witness'],
                statement=c['statement'],verification=c['verification'],quote=quote)


def proof_slots(scan, app, notes):
    """Classify the actual supplied binder positions, never a list of conclusions."""
    params,declared,context=scan['params'],scan['declared'],scan['context']
    check(0<=declared and max(declared,len(app))==len(params),'实参与形参不齐')
    check(all(type(p['proof']) is bool for p in params+context),'缺命题类型检查')
    slots=[]
    for i,p in enumerate(params):
        a=app[i] if i<len(app) else dict(direct=None,uses=[],refs=[],pending=True)
        if p['proof']:
            name=p['name'] if i<declared else '#'+str(i+1)
            slots.append((name,i,p,a))
    check(len(set(x[0] for x in slots))==len(slots)==len(notes) and
          set(notes)=={x[0] for x in slots},'遗漏、重名、多余或把数据当成证明')
    groups={k:[] for k in LABELS}
    for name,i,p,a in slots:
        note=notes[name]
        kind=note['kind']
        if i>=len(app):
            check(kind=='kept' and note['argument']=='未传入','部分应用不能消除尚未传入的前提')
        check(kind in groups and (kind=='expanded')==(i>=declared),'原形参与展开输入不能混计')
        check(string(note['argument']) and string(note['reason']),'需逐项说明')
        direct=a['direct']
        if direct is not None:
            check(type(direct) is int and direct>=0 and len(a['uses'])==1 and
                  a['uses'][0][0]==direct,'局部变量位置不符')
            check(note['argument']==a['uses'][0][1],'直接实参名不符')
            if direct<len(context):
                check(context[direct]['proof'] and kind in ('kept','expanded'),'直接转交原假设不能算消除')
        if note.get('head'):
            check(a['head']==note['head'],'构造项头部不符')
        check(set(note.get('refs',[]))<=set(a['refs']),'证明实参缺指定依赖')
        groups[kind].append(dict(name=name,type=p['type'],index=i+1,**note,term=a))
    return groups


def application(db, live, row, cases, cache):
    spec,scan=row['review'],row['scan']
    s=live[row['step']]
    site,ref=s['site'],s['source_ref']
    check(s['body_check'] and digest(s['body_check'])==row['receipt'] and
          (s['tool'],s['caller'])==(scan['tool'],scan['caller']),'目标证明项或回执变化')
    dst=locate(db,s['target'],s['caller'],site['sha'],site['caller_line'],cache)
    src=locate(db,s['source'],s['tool'],ref['sha'],ref['line'],cache)
    # An imported declaration can live in a renamed module. Recheck its actual copy as well.
    copy=locate(db,s['target'],s['tool'],row['copy_sha'],row['copy_line'],cache)
    check(copy['code_hash']==src['code_hash'] and copy['signature']==src['signature'],'目标依赖与源定理不符')
    proof=row['proof']
    check(proof['target_object']==s['body_check']['object_sha'] and
          len(proof['rounds'])==2 and all(SHA.fullmatch(h) for h in
          [*proof['rounds'],proof['scanner'],proof['source_object'],proof['scan_sha']])
          and digest(scan)==proof['scan_sha'],'实参核对回执不完整')
    check(len(scan['applications'])==len(spec) and spec,'调用次数不符')
    lines=cache[s['target'],site['sha']][1]
    check(len(re.findall(r"(?<![\w'])"+re.escape(s['tool'].split('.')[-1])+r"(?![\w'])",
                         site['quote']))==len(spec),'同一行调用数与证明项不符')
    results=[]
    for ordinal,(a,notes) in enumerate(zip(scan['applications'],spec),1):
        check(all(string(notes[k]) for k in ('lane','model','objects','retains','limit','result')),'缺少作用域或保留条件')
        groups=proof_slots(scan,a,notes['slots'])
        for group in groups.values():
            for p in group:
                p['code']=lines_at(lines,p['line'],p['end'],dst['line'],dst['end'])
                if p.get('provider'):
                    t=live[p['provider']]
                    check(p['kind']=='built' and t['target']==s['target'] and t['body_check'] and
                          t['caller']==s['caller'] and t['site']['sha']==site['sha'] and
                          t['site']['line']<=site['line'] and
                          t['body_check']['object_sha']==s['body_check']['object_sha'],'供应步骤须来自同一证明项')
                    if t['tool'] not in p['term']['refs']:
                        # Strict, named, one-level destructuring. The compiler's term must refer
                        # to the named local, and the source must bind it only once in this block.
                        code='\n'.join(cache[s['target'],site['sha']][3][t['site']['line']-1:site['line']])
                        m=re.match(r'\s*obtain\s+⟨([^⟨⟩]+)⟩\s*:=',code)
                        check(m and p['term']['direct'] is not None and
                              p['term']['direct']>=len(scan['context']) and
                              p['argument'] in [v.strip() for v in m[1].split(',')] and
                              len(re.findall(r'\bobtain\b|\bhave\b|\blet\b',code))==1,
                              '须为同一次构造中的直接绑定')
                    p['provider_name']=t['tool']
        key=digest([s['caller'],site['caller_hash'],s['tool'],src['code_hash'],
                    site['line']-site['caller_line'],ordinal])
        results.append(dict(id='P-'+key[:20],kind='application',step=row['step'],occurrence=ordinal,
            occurrences=len(spec),title=s['caller']+' → '+s['tool'],caller=s['caller'],tool=s['tool'],
            method=s['method'],target=s['target'],source=s['source'],site=site,ref=ref,
            source_hash=src['code_hash'],target_signature=dst['signature'],signature=src['signature'],
            inputs=scan['params'],context=[x for x in scan['context'] if x['proof']],
            discharged=groups['built'],remaining=groups['kept'],special=groups['special'],
            expanded=groups['expanded'],receipt=dict(proof,body=s['body_check'],copy_sha=copy['sha']),
            cases=[cases[c] for c in notes['cases']],
            **{k:notes[k] for k in ('lane','model','objects','retains','limit','result')}))
    return results


def hit(q,r):
    q=q.strip()
    if 'study' in r:
        return matches(q,*(r[k] for k in ('lane','id','study','title','scope','witness','blocks','preserves','statement')))
    return matches(q,*(r[k] for k in ('lane','id','title','source','target','method','model','objects','retains','limit','result')),
                   *(c['id'] for c in r['cases']),*(v for key in ('discharged','remaining','special','expanded')
                   for s in r[key] for v in (s['name'],s['type'],s['argument'],s['reason'],s.get('provider_name',''))))


def project(db,tools,payload,q='',mode='effects',page=None):
    data=payload.get('application_audit',{})
    warnings=[]
    cases={}
    for c in data.get('boundaries',[]):
        try:
            r=boundary(db,tools,c)
            check(r['id'] not in cases,'重复反例')
            cases[r['id']]=r
        except ERRORS:
            warnings.append(dict(reason='反例登记或行段变化，已暂停该例。'))
    if mode=='boundaries':
        rows=[x for x in cases.values() if hit(q,x)]
        return dict(results=rows,warnings=warnings,notice=BOUNDARY,
                    summary=dict(by_lane=dict(Counter(x['lane'] for x in rows))))
    if page is None:
        page=calls(db,tools,payload,'',False)
    live={identity(s):s for g in page['results'] for s in g['steps']}
    warnings.extend(page['warnings'])
    cache,rows={},{}
    for row in data.get('steps',[]):
        try:
            batch=application(db,live,row,cases,cache)
            check(not any(x['id'] in rows for x in batch),'重复目标正文')
            for x in batch:rows[x['id']]=x
        except ERRORS:
            warnings.append(dict(reason='原声明、实参、回执或反例不符，已暂停该调用。'))
    by_tool=defaultdict(list)
    by_caller=defaultdict(list)
    for r in rows.values():
        by_tool[r['tool'],r['source_hash']].append(r)
        by_caller[r['caller'],r['site']['caller_hash']].append(r)
    # Compose only reviewed edges with matching declaration bodies. These are
    # links to separately audited sites, not extra calls or inherited effects.
    def link(x):
        return dict(id=x['id'],caller=x['caller'],tool=x['tool'],model=x['model'],occurrence=x['occurrence'])
    for x in rows.values():
        x['upstream']=[link(r) for r in by_caller.get((x['tool'],x['source_hash']),())]
        x['downstream']=[link(r) for r in by_tool.get((x['caller'],x['site']['caller_hash']),())]
    if mode=='shared':
        # Include every peer of a matched call. Do not impute the other model's assumptions.
        selected=[x for group in by_tool.values() if len(group)>1 and
                  any(hit(q,v) or any(hit(q,rows[p['id']]) for p in v['upstream']) for v in group) for x in group]
    else:
        selected=[x for x in rows.values() if hit(q,x)]
    for x in selected:
        x['peers']=[link(v) for v in by_tool[x['tool'],x['source_hash']] if v is not x]
    return dict(results=selected,warnings=warnings,notice=NOTICE,summary=summary(selected))


def summary(rows):
    def counts(items):
        return dict(applications=len(items),targets=len({(x['caller'],x['site']['caller_hash']) for x in items}),
                    sites=len({x['step'] for x in items}),cross_study=sum(x['source']!=x['target'] for x in items),
                    **{k:len({(x['id'],p['index']) for x in items for p in x[k]})
                       for k in ('discharged','remaining','special','expanded')})
    credited=Counter({(x['id'],p['index']):p['provider_name'] for x in rows
                      for p in x['discharged'] if 'provider_name' in p}.values())
    return dict(**counts(rows),supplied_by=dict(credited),by_tool={k:counts([x for x in rows if x['tool']==k])
                                       for k in sorted({x['tool'] for x in rows})})


def merge(legacy,report,q):
    old=legacy['results']
    report['warnings']=legacy['warnings']+[v for v in report['warnings'] if v not in legacy['warnings']]
    if not old:return report
    if __package__:
        from .premise_effects import totals
    else:
        from premise_effects import totals
    info=totals(old)
    app=report['summary']
    info['legacy_discharged']=info['discharged']
    info['applications']=app
    info['discharged']+=app['discharged']
    info['targets']=len({(x['caller'],x['original']['site']['caller_hash']) for x in old}|
                        {(x['caller'],x['site']['caller_hash']) for x in report['results']})
    return dict(results=old+report['results'],summary=info,
                warnings=legacy['warnings']+[v for v in report['warnings'] if v not in legacy['warnings']],
                notice=NOTICE+' 旧版相邻传参记录按原规则分列。')


def compact(x):
    if x.get('kind')=='application':
        x['line']=x['site']['line']
        x['case_ids']=[v['id'] for v in x['cases']]
        for k in ('site','ref','receipt','signature','inputs','context','target_signature','source_hash','step','cases'):
            x.pop(k,None)
        for k in ('discharged','remaining','special','expanded'):
            x[k]=[dict(name=p['name'],argument=p['argument'],line=p['line']) for p in x[k]]
    else:
        for k in ('pin','quote_sha','quote','sha','witness','verification','statement'):
            x.pop(k,None)
