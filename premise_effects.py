"""Reviewed direct proof arguments. Deliberately no Lean elaboration or proof search."""
import json
import re
if __package__:
    from .method_view import check, digest, string, ID, SHA
    from .proof_tools import ERRORS, read_lines
    from .proof_calls import calls, identity, locate, matches
else:
    from method_view import check, digest, string, ID, SHA
    from proof_tools import ERRORS, read_lines
    from proof_calls import calls, identity, locate, matches

FILE = 'premise-effects-v1.json'
NOTICE = ('按目标调用位置和原声明入参去重，仅统计复核过的直接构造。'
          '保留项和构造条件仍需提供，不能据此推算净减少的假设数或研究增益。')
NAME = r"[^\W\d][\w']*"
PAIRS = {'(':')', '[':']', '{':'}', '⟨':'⟩'}


def terms(text):
    """Split at top level only. Reject unsupported syntax instead of guessing positions."""
    stack, parts, token = [], [], ''
    for c in text+' ':
        check(c not in '";|$«»', '复杂语法请人工核对')
        if c in PAIRS:
            stack.append(PAIRS[c])
        elif c in PAIRS.values():
            check(stack and stack.pop()==c, '括号未匹配')
        if stack or not c.isspace():
            token += c
        elif token:
            parts.append(token)
            token = ''
    check(not stack, '参数不完整')
    return parts


def application(entry, command, produces):
    """Only support straight-line have/obtain and positional applications."""
    command = ' '.join(command.split())
    names = []
    if not produces and command.startswith('exact '):
        right = command[6:]
    else:
        left,sep,right = command.partition(' := ')
        check(sep,'请核对直接赋值')
        m = re.fullmatch(r'have ('+NAME+r')|obtain ⟨([^⟨⟩]+)⟩',left)
        check(m,'只支持直接命名或单层解构')
        if produces:
            names = [s.strip() for s in (m[1] or m[2]).split(',') if s.strip()!='_']
            check(names and len(set(names))==len(names) and all(re.fullmatch(NAME,s) for s in names),
                  '见证名不明确')
    args = terms(right)
    tool = entry['lean']
    check(args and args[0] in (tool,tool.split('.')[-1]), '调用名不符')
    binders = []
    for b in terms(entry['binders']):
        match = re.fullmatch(r'\(('+NAME+r'(?:\s+'+NAME+r')*)\s*:\s*(.+)\)',b)
        check(match and ':=' not in b,'仅支持具名显式参数')
        for name in match[1].split():
            check(name!='_' and all(name!=k for k,_ in binders),'参数名有歧义')
            binders.append((name,match[2]))
    check(len(args)==len(binders)+1,'声明与实参数量不同，须核对上下文')
    inputs = []
    for (name,ty),a in zip(binders,args[1:]):
        check(re.fullmatch(r"[\w.']+",a) or (a.startswith('(') and a.endswith(')') and
              not re.match(r"^\(\s*[\w']+\s*:=",a)), '请人工核对命名参数或复杂表达式')
        inputs.append(dict(name=name,type=ty,argument=a))
    return names,inputs


DATA = re.compile(r'^(?:ℕ|ℤ|ℝ|ℚ|Nat|Int|Bool|Finset|List|Type\*?|Sort|Prop|Fin)(?:\s|$)')


def obligations(inputs,parameters):
    check(isinstance(parameters,list) and all(isinstance(k,str) for k in parameters)
          and len(parameters)==len(set(parameters)) and set(parameters)<={p['name'] for p in inputs},
          '数据参数必须一一对应原声明')
    out = [p for p in inputs if p['name'] not in parameters]
    for p in out:
        ty=p['type'].strip()
        check(not (DATA.match(ty) and not re.search(r'[=<>≤≥≠∈∣]',ty) or
                   re.fullmatch(r'[^=<>≤≥≠∈∣]+→\s*(?:ℕ|ℤ|ℝ|ℚ|Nat|Int|Bool)',ty)),
              '发现未标注的数据参数 '+p['name'])
    return out


def partition(names, inputs, parameters):
    premises = obligations(inputs,parameters)
    discharged = [p for p in premises if p['argument'] in names]
    check(discharged,'无直接消除的前提，请沿用调用检索和人工核对')
    return discharged,[p for p in premises if p not in discharged]


def endpoints(db,live,spec):
    target,caller = spec['target'],spec['caller']
    cache = {}
    def endpoint(key):
        span = spec[key]
        check(isinstance(span,list) and len(span)==2 and all(type(n)==int for n in span)
              and 0<span[0]<=span[1]<span[0]+20, '调用行范围无效')
        found = [s for s in live if s['target']==target and s['caller']==caller
                 and s['site']['line']==span[0]]
        check(len(found)==1 and found[0]['body_check'], '调用缺失、歧义或缺少证明项回执')
        s = found[0]
        ref,site = s['source_ref'],s['site']
        src = locate(db,s['source'],s['tool'],ref['sha'],ref['line'],cache)
        dst = locate(db,target,caller,site['sha'],site['caller_line'],cache)
        check(site['caller_line']<span[0] and span[1]<=dst['end'],'超出目标证明')
        cleaned = cache[target,site['sha']][3]
        code = '\n'.join(cleaned[span[0]-1:span[1]])
        names,inputs = application(src,code,key=='provider')
        info = dict(tool=s['tool'],method=s['method'],version=s['version'],source=s['source'],
                    signature=src['signature'],ref=ref,site=site,end=span[1],code=code,
                    inputs=inputs,receipt=s['body_check'],step=identity(s))
        return info,dst,names,cleaned
    p,dst,names,lines = endpoint('provider')
    c,other,_,_ = endpoint('consumer')
    check(dst==other and p['end']<c['site']['line'] and
          all(p['receipt'][k]==c['receipt'][k] for k in ('object_sha','refs_sha','version','scanner')),
          '必须来自同一目标、同一证明项，先构造再使用')
    check(all(not x.strip() for x in lines[p['end']:c['site']['line']-1]),
          '中间语句可能更换见证，须人工核对')
    def indent(step):
        first=lines[step['site']['line']-1]
        return len(first)-len(first.lstrip())
    check(indent(p)==indent(c),
          '构造和使用的缩进不一致')
    for step in (p,c):
        tail = next((s for s in lines[step['end']:dst['end']] if s.strip()),None)
        if tail:
            check(len(tail)-len(tail.lstrip())<=indent(step),
                  '调用可能有未包含的后续参数')
    return p,c,dst,names


def build(db, book, live, spec):
    fields = {'target','caller','provider','consumer','objects','parameters','blocked','cases'}
    check(isinstance(spec,dict) and set(spec) in (fields,fields|{'audit'}),'登记字段不完整或含有多余字段')
    target,caller = spec['target'],spec['caller']
    check(string(target) and string(caller) and string(spec['blocked']),'请填写目标和受阻例')
    objects = spec['objects']
    check(isinstance(objects,dict) and objects and all(re.fullmatch(NAME,k) and string(v)
          for k,v in objects.items()),'请填写代入对象')
    p,c,dst,names = endpoints(db,live,spec)
    check(all(re.search(r"(?<![\w'])"+re.escape(k)+r"(?![\w'])",c['signature']) for k in objects),
          '代入名未在原声明中出现')
    discharged,remaining = partition(names,c['inputs'],spec['parameters'])
    check(isinstance(spec['cases'],list) and all(string(k) and ID.fullmatch(k) for k in spec['cases']),
          '边界例编号无效')
    cases = []
    for k in spec['cases']:
        case = book.cases[k]
        check(case['study'] in (target,p['source'],c['source']) and case['sha'],'边界例来源不符')
        read_lines(db,case['study'],case['sha'])
        cases.append(case)
    result = dict(id='E-'+digest([p['step'],c['step']])[:20],target=target,caller=caller,
                title=p['tool']+' → '+c['tool'],target_signature=dst['signature'],
                original=c,provider=p,objects=objects,parameters=spec['parameters'],
                discharged=discharged,remaining=remaining,blocked=spec['blocked'],cases=cases,
                guard=book.records[target]['limits'])

    if 'audit' in spec:
        audit=spec['audit']
        check(isinstance(audit,dict) and set(audit)=={'provider_parameters','supplied','retained'},
              '请标明构造端数据、各已消项的依据和各保留项的来源')
        for key,rows in [('supplied',discharged),('retained',remaining)]:
            notes=audit[key]
            check(isinstance(notes,dict) and set(notes)=={s['name'] for s in rows} and
                  all(map(string,notes.values())),'逐项说明必须与实际传参完全一致')
        required=obligations(p['inputs'],audit['provider_parameters'])
        for field in discharged:
            check(not any(x['argument']==field['argument'] for x in p['inputs']),
                  '见证在构造前已有同名实参，须人工检查遮蔽')
        result['audit']=dict(**audit,requires=required,
            data=[v for v in c['inputs'] if v['name'] in spec['parameters']],
            cross_study=p['source']!=target)
    return result


def totals(rows):
    # One slot per occurrence. A single new object may fill several distinct obligations.
    def stats(batch):
        return dict(pairs=len(batch),targets=len({(x['caller'],x['original']['site']['caller_hash']) for x in batch}),
            discharged=len({(x['original']['step'],p['name']) for x in batch for p in x['discharged']}),
            audited=sum('audit' in x for x in batch),
            cross_study_pairs=sum(x['provider']['source']!=x['target'] for x in batch))
    providers = sorted({x['provider']['method'] for x in rows})
    return dict(**stats(rows),by_method={k:stats([x for x in rows if x['provider']['method']==k])
                                          for k in providers})


def load(path):
    if not path.is_file():
        return []
    pack = json.loads(path.read_bytes())
    check(pack['format']==1 and isinstance(pack['entries'],list) and
          pack['digest']==digest(pack['entries']),'记录校验失败')
    return pack['entries']


def project(db,tools,payload,path,snapshot,q,page=None):
    result = dict(results=[],warnings=[],notice=NOTICE,summary=totals([]))
    try:
        visible = []
        for item in load(path):
            check(isinstance(item['prior'],list) and all(SHA.fullmatch(s) for s in item['prior']),
                  '快照格式不符')
            if snapshot and snapshot in item['prior']:
                continue
            visible.append(item)
    except ERRORS+(OSError,):
        result['warnings'].append(dict(reason='前提记录包异常，已停用。'))
        return result
    if not visible:
        return result
    if page is None:
        page = calls(db,tools,payload,'',False)
    result['warnings'].extend(page['warnings'])
    live = [s for row in page['results'] for s in row['steps']]
    seen = set()
    for item in visible:
        try:
            r = build(db,tools.book,live,item['spec'])
            check(r==item['record'] and r['id'] not in seen,'原件或记录变化')
            seen.add(r['id'])
            if matches(q,r['id'],r['target'],r['caller'],r['title'],r['original']['signature'],
                       *(s[k] for s in [r['provider'],r['original']] for k in ('source','method')),
                       *(c['id'] for c in r['cases']),r['blocked'],*r['objects'].values(),
                       *(x['name'] for x in r['discharged']),*(x['argument'] for x in r['discharged'])):
                result['results'].append(r)
        except ERRORS:
            result['warnings'].append(dict(reason='前提记录、证明位置或边界证据有变化，已暂停该项。'))
    result['summary']=totals(result['results'])
    return result


def drafts(db,tools,payload,path,snapshot,q):
    # Discover adjacent calls. Raw data arguments stay unclassified.
    page = calls(db,tools,payload,'',False)
    checked = project(db,tools,payload,path,snapshot,'',page)
    seen = {r['id'] for r in checked['results']}
    warnings = checked['warnings']+[s for s in page['warnings'] if s not in checked['warnings']]
    result = dict(results=[],warnings=warnings,
        notice='仅供复核，含数据传递。未确认是证明前提，未计入已消项。原文对齐后再登记。')
    for group in page['results']:
        steps=sorted(group['steps'],key=lambda s:s['site']['line'])
        for first,second in zip(steps,steps[1:]):
            if not first['body_check'] or not second['body_check'] or first['target']!=second['target']:
                continue
            start,stop = first['site']['line'],second['site']['line']
            if not 0<stop-start<=20:
                continue
            if not matches(q,first['target'],first['caller'],first['tool'],second['tool'],
                           first['source'],second['source'],first['method'],second['method']):
                continue
            uid='E-'+digest([identity(first),identity(second)])[:20]
            if uid in seen:
                continue
            spec=dict(target=first['target'],caller=first['caller'],provider=[start,stop-1])
            # Most syntactically unsupported pairs cannot be fixed by extending the span.
            if not re.match(r'\s*(?:have |obtain |exact )',second['site']['quote']):
                continue
            for end in range(stop,stop+20):
                spec['consumer']=[stop,end]
                try:
                    p,c,_,names=endpoints(db,steps,spec)
                except ERRORS:
                    continue
                linked=[v for v in c['inputs'] if v['argument'] in names]
                if linked:
                    result['results'].append(dict(id=uid,**spec,title=p['tool']+' → '+c['tool'],
                        file=c['site']['file'],sha=c['site']['sha'],linked=linked,
                        provider_inputs=p['inputs'],original_inputs=c['inputs'],
                        code=p['code']+'\n'+c['code'],reviewed=False))
                    seen.add(uid)
                break
    return result
