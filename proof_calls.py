"""Snapshot-bound goal queries. No live project reads, external execution or implicit promotion."""
from collections import defaultdict
import re
if __package__:
    from .method_view import check,digest,edition,CATALOG
    from .proof_tools import Tools,REVIEW,ERRORS,inspect_entry
    from .mm_lemmas import synthesize
else:
    from method_view import check,digest,edition,CATALOG
    from proof_tools import Tools,REVIEW,ERRORS,inspect_entry
    from mm_lemmas import synthesize


def identity(step):
    site=step['site']
    return digest([step['target'],site['sha'],site['line'],step['caller'],step['source'],step['tool']])


def matches(q,*values):
    q=q.strip().casefold()
    if not q:return True
    if re.fullmatch(r'r\d+',q):
        return any(re.search(r'(?<![a-z0-9])'+q+r'(?!\d)',v.casefold()) for v in values)
    return any(q in v.casefold() for v in values)


def locate(db,k,name,sha,line,cache):
    hit=db.execute('select code_hash from decls d join files f using(study,path) '
        'where d.study=? and f.digest=? and d.line=? and d.qualified=?',(k,sha,line,name)).fetchone()
    check(hit,'声明缺失')
    e=inspect_entry(db,k,[sha,line,name,hit[0]],cache)
    check(not e['risks'],'证明需要进一步核对')
    return e


def calls(db,tools,payload,q,pending):
    book=tools.book
    receipts=payload.get('body_checks',{})
    excluded=payload.get('excluded_steps',{})
    accepted=set()
    groups={}
    omissions=[]
    queue=defaultdict(list)
    warnings=list(tools.issues)
    cache={}
    def eligible(k):
        return k in tools.cards and tools.cards[k]['kind'] not in ('audit','design','stale')
    for s in book.steps:
        source,target=s['source'],s['target']
        if not eligible(source) or not eligible(target):continue
        uid=identity(s)
        if uid in accepted:continue
        site,ref=s['site'],s['source_ref']
        evidence=receipts.get(uid)
        if evidence:
            try:
                check(evidence['caller_hash']==site['caller_hash'],'调用者版本不符')
                a=locate(db,source,s['tool'],ref['sha'],ref['line'],cache)
                check(a['code_hash']==evidence['source_hash'],'来源声明版本不符')
                check(all(re.fullmatch('[0-9a-f]{64}',evidence[k])
                          for k in ('object_sha','refs_sha','scanner')),'回执摘要不符')
            except ERRORS:
                warnings.append(dict(study=target,reason='证明项回执不符，已停用。'))
                queue[target].append(dict(reason='复核回执',caller=s['caller'],tool=s['tool']))
                continue
        accepted.add(uid)
        if pending or not matches(q,target,s['caller'],source,s['tool'],s['method']): continue
        if db.execute("select 1 from decls where study=? and qualified=? and code_hash=? and ltrim(signature) like 'private %'",
                      (target,s['caller'],site['caller_hash'])).fetchone():
            omissions.append(dict(target=target,caller=s['caller'],reason='历史调用者为私有声明，未计公开目标。'))
            continue
        try:
            e=locate(db,target,s['caller'],site['sha'],site['caller_line'],cache)
            check(e['code_hash']==site['caller_hash'],'目标版本不符')
        except ERRORS:
            warnings.append(dict(study=target,reason='目标未通过公开声明核对，未计入。'))
            continue
        card=tools.cards[target]
        anchors=[card.get('pick')]+[x['pick'] for x in card.get('checked',[])]
        is_entry=card['kind'] in ('proof','review') and [site['sha'],site['caller_line'],
                  s['caller'],site['caller_hash']] in anchors
        k=(s['caller'],site['caller_hash'])
        r=groups.setdefault(k,dict(id=s['caller']+'@'+site['caller_hash'][:12],caller=s['caller'],
            signature=e['signature'],target=target,targets=[],checked_entry=False,steps=[],
            reported_status=book.records[target]['status'],guard=book.records[target]['limits']))
        if target not in r['targets']:r['targets'].append(target)
        r['checked_entry'] |= is_entry
        r['steps'].append(dict(s,body_check=evidence,at_entry=is_entry))
    skips=[]
    for m in book.cards.values():
        if not eligible(m['source']):continue
        for u in m['uses']:
            if u['kind']!='reported' or not eligible(u['target']):continue
            if (not u.get('steps') and u.get('reported_kind') in ('proof','internal')
                    and matches(q,u['target'],m['source'],m['id'])):
                queue[u['target']].append(dict(method=m['id'],reason='尚未标注目标定理和调用步骤',
                                             evidence=u['evidence'],why=u['why']))
            for step in u.get('steps',[]):
                s=dict(step,method=m['id'],version=m['version'],target=u['target'],source=m['source'])
                uid=identity(s)
                if uid in accepted:continue
                if uid in excluded:
                    if matches(q,u['target'],s['caller'],s['source'],s['tool']):
                        skips.append(dict(caller=s['caller'],tool=s['tool'],target=s['target'],reason=excluded[uid]))
                    continue
                if matches(q,u['target'],s['caller'],s['source'],s['tool'],m['id']):
                    queue[u['target']].append(dict(s,reason='登记自述，待核对目标证明项和实际作用'))
    for k,c in tools.cards.items():
        if c['kind'] in ('auto','stale') and matches(q,k,c['title']):
            queue[k].append(dict(reason='新入口或原件变化，待检查',pick=c.get('pick')))
    for r in groups.values():
        r['has_body_check']=any(t['body_check'] for t in r['steps'])
        r['cross_study']=any(t['source']!=t['target'] for t in r['steps'])
        r['entry_body_check']=any(t['at_entry'] and t['body_check'] for t in r['steps'])
        r['cross_entry_body_check']=any(t['at_entry'] and t['body_check'] and t['source']!=t['target'] for t in r['steps'])
    def recent(k):
        return (book.revs.get(k,0) or 0,max(re.findall(r'20\d{6}',k),default=''),k)
    if pending:
        rows=[dict(id=k,target=k,title=book.records[k]['title'],items=queue[k],
                   revision=book.revs.get(k)) for k in sorted(queue,key=recent,reverse=True)]
        return dict(results=rows,excluded=skips,warnings=warnings,notice='按接收版本、编号日期倒序。自述和新入口只排队。私有辅助或同文副本单列。')
    rows=sorted(groups.values(),key=lambda r:(r['entry_body_check'],r['has_body_check'],recent(r['target'])),reverse=True)
    stats={k:sum(r[k] for r in rows) for k in ['checked_entry','cross_study','has_body_check','entry_body_check','cross_entry_body_check']}
    steps=[t for r in rows for t in r['steps']]
    stats.update(target_proofs=len(rows),steps=len(steps),body_steps=sum(bool(t['body_check']) for t in steps),
                 cross_steps=sum(t['source']!=t['target'] for t in steps))
    return dict(results=rows,counts=stats,excluded=omissions,warnings=warnings,notice='按目标声明全名与证明正文摘要去重，筛选后统计。入口命中要求实际调用者就是已核入口。证明项回执来自本地编译件，其他为源码证据。未测检索造成的新增成功率，未判定原问题已解。')


def cases(db,tools,payload,q):
    rows=[]
    warnings=list(tools.issues)
    cache={}
    for plan in payload.get('joint_goals',[]):
        ids={e['study'] for e in plan['refs']}
        if not matches(q,plan['id'],plan['title'],*ids,*(e['lean'] for e in plan['refs'])):continue
        if not ids<=tools.cards.keys():continue
        try:
            sources=[]
            for ref in plan['refs']:
                k=ref['study']
                check(tools.cards[k]['kind'] in ('proof','review') and
                      digest(tools.book.records[k])==ref['pin'],'原登记失效')
                e=inspect_entry(db,k,ref['pick'],cache)
                check(not e['risks'] and e['lean']==ref['lean'],'引理已变化')
                sources.append({s:e[s] for s in ('study','lean','signature','sha','line','file','code_hash')})
            counter=[]
            for k,pin in plan['cases'].items():
                x=tools.book.cases[k]
                check(digest({f:x[f] for f in ('id','study','sha','statement','scope','witness')})==pin,'反例失效')
                counter.append(x)
            answer=synthesize(plan['scope'])
            rows.append(dict(id=plan['id'],title=plan['title'],target=plan['target'],guard=plan['guard'],
                scope=plan['scope'],sources=sources,cases=counter,**answer))
        except ERRORS:
            warnings.append(dict(id=plan['id'],reason='证据版本或引用变动，已暂停该目标。'))
    return dict(results=rows,warnings=warnings,notice='固定上下文内按对象标识合取。反例只约束注明的对象与范围。试算和缺口均不算新证明。')


def page(db,home,book,snapshot,mode,q='',limit=20,offset=0):
    check(mode in ('joint','calls','pending','effects','shared','boundaries','drafts') and 0<=limit<=200 and offset>=0,'请选 joint、calls、effects、shared、boundaries、drafts 或 pending，并检查分页')
    payload={}
    if book.version:
        obj=edition(home/CATALOG,snapshot)
        check(digest(obj['payload'])==book.version,'方法版本变化，请重开工作台')
        payload=obj['payload']
    tools=Tools(db,home/REVIEW,book,snapshot)
    if mode in ('effects','shared','boundaries','drafts'):
        if __package__:
            from .premise_effects import project,drafts,FILE
        else:
            from premise_effects import project,drafts,FILE
        if mode=='drafts':
            result=drafts(db,tools,payload,home/FILE,snapshot,q)
        else:
            if __package__:
                from . import premise_audit as audit
            else:
                import premise_audit as audit
            live=calls(db,tools,payload,'',False) if mode=='effects' else None
            result=audit.project(db,tools,payload,q,mode,live)
            if mode=='effects':
                old=project(db,tools,payload,home/FILE,snapshot,q,live)
                result=audit.merge(old,result,q)
    else:
        result=cases(db,tools,payload,q) if mode=='joint' else calls(db,tools,payload,q,mode=='pending')
    result.update(total=len(result['results']),offset=offset,mode=mode)
    result['results']=result['results'][offset:offset+limit]
    return result
