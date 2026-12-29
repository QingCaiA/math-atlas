"""Read-only projection of MathAtlas research.db. Vendored unchanged by AgentAtlas.

No file paths from a card are opened. Only the fixed, optional local editorial
catalog and eligible records in the caller's snapshot are inputs. Never reads
chat, tasks, scores, trial directories, or a different revision.
"""
import hashlib
import json
import re
import zlib
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .proof_text import scan as scan_lean, uncomment
else:
    from proof_text import scan as scan_lean, uncomment

CATALOG = 'methods-v1.json'
KINDS = {'proof':'已核对证明使用', 'external':'独立外部应用', 'reported':'登记自述待核',
         'internal':'同项证明内使用',
         'name':'仅名称或副本相同', 'interface':'条件接口', 'blocked':'迁移受阻',
         'revision':'验收修订', 'progress':'后续进展', 'context':'范围对照'}
NOTICE = ('方法只供定位和条件核对。证明使用须有目标端证据，名称、承接、接口及组合通过均不计入。'
          '未命中不代表没有反例或已有原创性。历史视图按所选快照和当前注释重建，不能用于盲评。')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}')
SHA = re.compile('[0-9a-f]{64}')
CORE = 'id source version title theorem inputs quantifiers requires output limits evidence'.split()
USE = 'target kind why missing evidence'.split()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def string(s):
    return isinstance(s, str) and 0 < len(s.strip()) <= 2000


def strings(items, nonempty=False):
    return isinstance(items, list) and (not nonempty or items) and all(map(string, items))


def validate(row, application=False):
    """Strict allowlist, including nested evidence and aggregate-only evaluation fields."""
    fields = USE if application else CORE
    optional = {'topics','independence','steps'} if application else {'topics','cases','holdout'}
    check(isinstance(row, dict) and set(fields) <= row.keys() <= set(fields)|optional, '方法字段缺失或不支持')
    for key in fields:
        if key not in ('requires', 'missing', 'evidence'):
            check(string(row[key]), '方法文本无效 '+key)
    for key in ('id','source','target'):
        if key in row:
            check(ID.fullmatch(row[key]), '方法标识无效')
    for key in ('topics','cases'):
        check(strings(row.get(key,[])) and all(ID.fullmatch(k) for k in row.get(key,[])), '关联编号无效')
    if application:
        check(row['kind'] in KINDS and strings(row['missing']), '应用类型或未满足条件无效')
        if row['kind'] in ('proof','external','internal'):
            check(not row['missing'], '仍缺条件的应用不能计为证明使用')
        if row['kind']=='external':
            check(string(row.get('independence')) and len(row['evidence'])>=2, '需另列独立性依据及原件')
        else:
            check('independence' not in row,'独立性说明只适用于外部应用')
        if row['kind'] in ('interface','blocked','name'):
            check(row['missing'], '请写明待核条件或阻碍')
    else:
        check(row['id'].startswith('M-') and strings(row['requires'], True), '方法编号或前提无效')
        if 'holdout' in row:
            h = row['holdout']
            check(isinstance(h,dict) and set(h)=={'split','tested','passed','protocol_sha'}
                  and h['split'] in ('study','family','time')
                  and type(h['tested']) is int and type(h['passed']) is int
                  and 0 <= h['passed'] <= h['tested'] and h['tested'] > 0
                  and string(h['protocol_sha']) and SHA.fullmatch(h['protocol_sha']), '留出仅可记录协议摘要、划分与汇总数')
    refs = row['evidence']
    check(isinstance(refs,list) and 1 <= len(refs) <= 20, '必须提供方法原件')
    for ref in refs:
        check(isinstance(ref,dict) and {'sha','line'} <= ref.keys() <= {'sha','line','lean','match'}
              and string(ref['sha']) and SHA.fullmatch(ref['sha']) and type(ref['line']) is int
              and ref['line'] > 0 and all(string(t) for t in (ref.get('lean','-'),ref.get('match','-'))),
              '方法定位需要完整 SHA-256 和正行号')
    if application and row['kind'] in ('proof','external','internal'):
        check(any('match' in r for r in refs), '须定位目标证明中的实际使用行')
    if application and ('steps' in row or row['kind']=='internal'):
        steps = row.get('steps')
        check(row['kind'] in ('proof','internal') and isinstance(steps,list) and 1 <= len(steps) <= 20,
              '只有具体证明使用可附步骤')
        seen = set()
        for step in steps:
            check(isinstance(step,dict) and set(step)=={'at','tool','caller','inputs','result','role'}
                  and all(string(v) for k,v in step.items() if k!='at'), '使用步骤字段无效')
            at = step['at']
            check(type(at) is int and 0 <= at < len(refs) and 'match' in refs[at],
                  '步骤必须引用目标证据中的调用行')
            key = (step['tool'],refs[at]['sha'],refs[at]['line'])
            check(key not in seen, '目标步骤重复')
            seen.add(key)


def call_site(body, ref, step, checked_hash=None):
    """Check a lexical call inside a named theorem body, not a Lean elaboration.

    Use the proof suffix rather than the full declaration so that a name in
    a binder, type, comment or adjacent declaration cannot validate a step.
    """
    cleaned = list(uncomment(body.splitlines()))
    line = ref['line']
    name = step['tool'].rsplit('.',1)[-1]
    token = re.compile(r"(?<![\w'.])(?:[\w']+\.)*"+re.escape(name)+r"(?![\w'])")
    for start,kind,_,caller,_,code,proof,end in scan_lean(body):
        if not (start <= line <= end and caller==step['caller'] and kind in ('theorem','lemma') and proof):
            continue
        parts = proof.split('\n')
        i = line - (end-len(parts)+1)
        if i < 0:
            continue
        # Preserve the column after := on the first line. A match can
        # include a prefix on that line, but the name must be in the proof.
        raw = cleaned[line-1]
        offset = len(raw)-len(parts[i])
        code_line = re.sub(r'"(?:\\.|[^"\\])*"',lambda m:' '*len(m[0]),raw)
        for hit in re.finditer(re.escape(ref['match']),code_line):
            # Receiver notation has no namespace at the call site. Only accept
            # it with a matching reviewed proof-body receipt for this exact pair.
            if checked_hash==code and hit.start()>=offset and re.search(
                    r"\."+re.escape(name)+r"(?![\w'])",hit[0]):
                return dict(caller_line=start,caller_hash=code)
            if any(hit.start() <= t.start() and t.end() <= hit.end() and t.start() >= offset
                   and (step['tool']==t[0] or step['tool'].endswith('.'+t[0]))
                   for t in token.finditer(code_line)):
                return dict(caller_line=start,caller_hash=code)
    raise ValueError('使用行未在指定目标定理的证明体内匹配工具名')


def inline(record):
    """Two optional lists. A registration can only attest its own sources."""
    sid = record['id']
    for key in ('methods','method_uses'):
        check(isinstance(record.get(key,[]),list), key+' 必须是数组')
    seen = set()
    for row in record.get('methods',[]):
        validate(row)
        check(row['source']==sid and row['id'].startswith('M-'+sid+'-') and row['id'] not in seen,
              '方法编号应为 M-本次研究编号-短名，且不重复')
        seen.add(row['id'])
        yield row, None
    for entry in record.get('method_uses',[]):
        check(isinstance(entry,dict) and string(entry.get('method')) and ID.fullmatch(entry['method'])
              and entry['method'].startswith('M-') and string(entry.get('version')), '请指定源方法和版本')
        use = {k:v for k,v in entry.items() if k not in ('method','version')}
        validate(use, True)
        check(use['target']==sid, '应用证据只能来自本次登记')
        yield use, (entry['method'],entry['version'])


def check_registration(record, paths, scan):
    """Validate before registering and again against the archived bytes at build."""
    rows = list(inline(record))
    pending = {r['sha'] for row,_ in rows for r in row['evidence']}
    for filename in sorted(set(paths)):
        if not pending:
            break
        path = Path(filename)
        if path.suffix.lower() not in ('.md','.txt','.tex','.lean'):
            continue
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        if sha not in pending:
            continue
        body = raw.decode('utf-8-sig','replace')
        lines = body.splitlines()
        decls = {(d[0],d[3]) for d in scan(body)} if path.suffix.lower()=='.lean' else set()
        for row,_ in rows:
            for r in row['evidence']:
                if r['sha']==sha:
                    check(anchored(lines,r) and ('lean' not in r or (r['line'],r['lean']) in decls),
                          '方法原件行号、使用片段或 Lean 入口不匹配')
            for step in row.get('steps',[]):
                ref = row['evidence'][step['at']]
                if ref['sha']==sha:
                    check(path.suffix.lower()=='.lean','步骤需要目标 Lean 原件')
                    call_site(body,ref,step)
        pending.remove(sha)
    check(not pending, '方法证据须来自本次选定的文稿或 Lean 根')


def anchored(lines, ref):
    line = ref['line']
    return 1 <= line <= len(lines) and lines[line-1].strip() and ref.get('match','') in lines[line-1]


def resolve(db, sid, refs, steps=(), checks=None, source=None):
    result = []
    for ref in refs:
        sha, line = ref['sha'], ref['line']
        item = db.execute('select f.path,b.encoded from files f join blobs b on f.digest=b.digest '
                          'where f.study=? and f.digest=? order by f.path limit 1',(sid,sha)).fetchone()
        check(item is not None, '原件已变更或缺失')
        path = re.split(r'[/\\]',item[0])[-1]
        check(path.lower().endswith(('.md','.txt','.tex','.lean')), '不支持的方法证据格式')
        raw = zlib.decompress(item[1])
        check(hashlib.sha256(raw).hexdigest()==sha, '原件摘要不符')
        lines = raw.decode('utf-8-sig','replace').splitlines()
        check(anchored(lines,ref), '定位行已变化')
        if 'lean' in ref:
            check(db.execute('select 1 from decls d join files f using(study,path) '
                             'where study=? and f.digest=? and d.line=? and d.qualified=?',
                             (sid,sha,line,ref['lean'])).fetchone(), 'Lean 入口已变更')
        item = dict(**ref,study=sid,file=path,quote=lines[line-1].strip()[:320])
        for step in steps:
            if step['at']==len(result):
                check(path.lower().endswith('.lean'),'步骤需要目标 Lean 原件')
                uid=digest([sid,sha,line,step['caller'],source,step['tool']])
                receipt=(checks or {}).get(uid)
                body_hash=None
                if receipt:
                    check(all(SHA.fullmatch(receipt.get(f,'')) for f in
                              ('caller_hash','object_sha','scanner','refs_sha','source_hash')),
                          '缺少证明项回执摘要')
                    body_hash=receipt['caller_hash']
                item.update(call_site(raw.decode('utf-8-sig','replace'),ref,step,body_hash))
                if receipt:
                    check(body_hash==item['caller_hash'],'证明项回执与目标不符')
                check(db.execute('select 1 from decls d join files f using(study,path) '
                                 'where study=? and f.digest=? and d.line=? and d.qualified=? and d.code_hash=?',
                                 (sid,sha,item['caller_line'],step['caller'],item['caller_hash'])).fetchone(),
                      '目标定理位置或正文摘要变化')
        result.append(item)
    return result


def validate_archived(db, record):
    for row,_ in inline(record):
        resolve(db,record['id'],row['evidence'],row.get('steps',[]))


def edition(path, snapshot):
    """A frozen library keeps the annotations available before a review batch."""
    data = json.loads(path.read_text('utf-8-sig'))
    for previous in data.get('history',[]):
        if snapshot and snapshot in previous['snapshots']:
            return previous['catalog']
    return data


def catalog(path,snapshot=None,checks=None):
    if not path.is_file():
        return {}, [], None, []
    data = edition(path,snapshot)
    check(data.get('format')==1 and digest(data['payload'])==data['digest'], '方法注释包校验失败')
    payload = data['payload']
    if checks is not None:
        checks.update(payload.get('body_checks',{}))
    return payload['pins'], payload['methods'], data['digest'], payload.get('reviewed_uses',[])


def material(row):
    # Search values only. Avoid matching JSON field names like "missing".
    if isinstance(row,dict):
        return ' '.join(material(v) for k,v in row.items() if k not in ('sha','record_sha','protocol_sha'))
    if isinstance(row,list):
        return ' '.join(map(material,row))
    return str(row)


class Book:
    def __init__(self, db, path, active=lambda k: True, revisions=None, snapshot=None):
        self.records, self.cards, self.cases = {}, {}, {}
        self.steps = []
        self.revs, self.warnings = revisions or {}, []
        self.edges = []
        self.version = None
        if db is None:
            return
        self.records = {k:json.loads(v) for k,v in db.execute('select id,doc from studies') if active(k)}
        for k,sid,v in db.execute('select id,study,doc from cases order by id'):
            if sid in self.records and active(k):
                obj = json.loads(v)
                self.cases[k] = self.case(db,k,sid,obj)
        for a,b,t,raw in db.execute("select src,dst,kind,doc from edges where kind!='调度' order by src,dst"):
            if a in self.records and b in self.records and a!=b:
                info = json.loads(raw)
                origin = db.execute('select digest from files where study=? and path=?',(b,info.get('source'))).fetchone()
                info['sha'] = origin[0] if origin else None
                self.edges.append((a,b,t,info))
        body_checks = {}
        pins,seed,self.version,reviews = catalog(path,snapshot,body_checks)
        audited = defaultdict(list)
        for row in reviews:
            audited[row['method'],row['version']].append(row['use'])
        additions = defaultdict(list)
        local = []
        for sid,doc in self.records.items():
            if 'methods' not in doc and 'method_uses' not in doc:
                continue
            try:
                rows = list(inline(doc))
            except (TypeError,ValueError,KeyError):
                self.warn(sid,'登记方法格式异常，未采用')
                continue
            for row,link in rows:
                if link:
                    additions[link].append(row)
                else:
                    local.append(row)
        hashes = {k:digest(v) for k,v in self.records.items() if k in pins}

        def bind(sid, row, edited, source=None):
            if edited:
                check(sid in pins and pins[sid]==hashes.get(sid),'登记版本与注释不符')
            refs = resolve(db,sid,row['evidence'],row.get('steps',[]),body_checks if edited else None,source)
            doc = self.records[sid]
            return dict(evidence=refs,record_sha=digest(doc),study_rev=self.revs.get(sid),
                        reported_status=doc['status'],verification=doc['verification'])

        duplicates = Counter(r['id'] for r in seed+local if r['source'] in self.records)
        for original,edited in [(r,True) for r in seed]+[(r,False) for r in local]:
            core = dict(original)
            uses = core.pop('uses',[])
            sid,mid = core['source'],core['id']
            if sid not in self.records:
                continue
            try:
                validate(core)
                check(duplicates[mid]==1,'方法标识冲突')
                core.update(bind(sid,core,edited))
            except (ValueError,zlib.error) as e:
                self.warn(sid,str(e))
                continue
            core['topics'] = self.topics(core)
            core['origin'] = 'curated' if edited else 'reported'
            core['holdout'] = (dict(status='reported_aggregate',**core['holdout']) if 'holdout' in core
                               else dict(status='untested'))
            core['holdout']['boundary'] = '历史回看、同题改写及模拟测试均不算独立留出。只接收汇总，未核实样本独立性。'
            core['uses'] = []
            extra = additions.pop((mid,core['version']),[])
            verified = audited.pop((mid,core['version']),[])
            for entry,reviewed in ([(u,edited) for u in uses]+[(u,True) for u in verified]
                                   +[(u,False) for u in extra]):
                target = entry['target']
                if target not in self.records:
                    continue
                try:
                    validate(entry,True)
                    link = {**entry,**bind(target,entry,reviewed,sid),'topics':self.topics(entry)}
                    if entry.get('steps'):
                        check((sid==target)==(entry['kind']=='internal'),'本题步骤与跨题使用类别不符')
                        if reviewed:
                            check(pins.get(sid)==hashes.get(sid) and sid in pins,'方法来源版本不符')
                        sources = {e['lean']:e for e in core['evidence'] if 'lean' in e}
                        enriched = []
                        for step in entry['steps']:
                            check(step['tool'] in sources,'步骤所用引理不在来源方法证据中')
                            site = link['evidence'][step['at']]
                            check(sid!=target or step['tool']!=step['caller'],'递归引用不计复用')
                            receipt=body_checks.get(digest([target,site['sha'],site['line'],step['caller'],sid,step['tool']])) if reviewed else None
                            if receipt:
                                ref=sources[step['tool']]
                                check(db.execute('select 1 from decls d join files f using(study,path) where d.study=? '
                                    'and f.digest=? and d.line=? and d.qualified=? and d.code_hash=?',
                                    (sid,ref['sha'],ref['line'],step['tool'],receipt['source_hash'])).fetchone(),
                                    '证明项回执与来源不符')
                            enriched.append(dict(step,source_ref=sources[step['tool']],site=site))
                        link['steps']=enriched
                    if not reviewed:
                        link.update(reported_kind=link['kind'],kind='reported')
                        cited = {(r['sha'],r['line']) for r in link['evidence'] if r.get('match')}
                        if cited and any(u['target']==target and u['kind']==entry['kind'] and
                               cited <= {(s['site']['sha'],s['site']['line']) for s in u['steps']}
                               for u in core['uses'] if u.get('steps')):
                            # A reviewed use supersedes the same self-report only.
                            continue
                    link['label'] = KINDS[link['kind']]
                    core['uses'].append(link)
                except (ValueError,zlib.error) as e:
                    self.warn(target,str(e),mid)
            keys = [k for k in core.get('cases',[]) if k in self.cases]
            core['cases'] = [self.cases[k] for k in keys]
            core['revisions'] = [u['target'] for u in core['uses'] if u['kind']=='revision']
            core['checked_targets'] = sorted({u['target'] for u in core['uses'] if u['kind']=='proof' and u['target']!=sid})
            core['external_targets'] = sorted({u['target'] for u in core['uses'] if u['kind']=='external' and u['target']!=sid})
            self.cards[mid] = core
            for use in core['uses']:
                if use['kind'] not in ('proof','internal'):
                    continue
                for step in use.get('steps',[]):
                    self.steps.append(dict(step,method=mid,version=core['version'],source=sid,
                        title=core['title'],target=use['target'],kind=use['kind'],label=use['label'],
                        topics=use['topics'],why=use['why']))
        for items in additions.values():
            for item in items:
                self.warn(item['target'],'未找到对应的可见方法版本，未计复用')
        for (mid,_),items in audited.items():
            for item in items:
                if item['target'] in self.records and mid in self.cards:
                    self.warn(item['target'],'步骤来源版本不符，未计复用',mid)

    def topics(self, row):
        return [k for k in row.get('topics',[]) if k in self.records]

    def case(self,db,key,sid,v):
        obj = {k:v.get(k,'') for k in ('title','statement','witness','scope','verification')}
        obj.update(id=key,study=sid,line=v.get('line',1))
        row = db.execute('select digest from files where study=? and path=?',(sid,v.get('source'))).fetchone()
        obj['sha'] = row[0] if row else None
        return obj

    def warn(self,sid,msg,mid=None):
        self.warnings.append(dict(study=sid,method=mid,reason=msg))

    @staticmethod
    def keys(card):
        keys = {card['id'],card['source'],*card['topics']}
        for u in card['uses']:
            keys.update([u['target'],*u['topics']])
        for case in card['cases']:
            keys.update([case['id'],case['study']])
        return keys

    def related(self, keys):
        """One-hop context only. No promotion of successor studies to applications."""
        seen = set()
        for a,b,t,doc in self.edges:
            if a in keys and b not in keys and b not in seen:
                seen.add(b)
                v = self.records[b]
                yield dict(study=b,parent=a,title=v['title'],status=v['status'],study_rev=self.revs.get(b),
                           review=bool(re.search('修订|更正|替代|撤回|勘误',v['title']+v['status']+doc.get('relation',''))))

    def incoming(self, keys):
        """Reverse lookup for a new target. Only direct theorem-evolution references qualify."""
        links = defaultdict(list)
        for a,b,t,edge in self.edges:
            if t=='定理演化' and b in keys and edge['sha']:
                links[a].append(dict(source=a,target=b,kind='lead',relation=edge.get('relation',''),
                                     sha=edge['sha'],line=edge.get('line')))
        return links

    def guard(self, ids):
        selected = {k for k in ids if k in self.records or k in self.cards}
        leads = self.incoming(selected)
        cards = [c for c in self.cards.values() if self.keys(c)&selected or c['source'] in leads]
        cases = {v['id']:v for v in self.cases.values() if v['study'] in selected}
        changes = []
        for row in cards:
            cases.update((x['id'],x) for x in row['cases'])
            for u in row['uses']:
                if u['kind'] in ('revision','blocked','progress'):
                    changes.append(dict(method=row['id'],study=u['target'],kind=u['kind'],why=u['why']))
        involved = selected | {k for c in cards for k in self.keys(c)}
        review = [v for v in self.related(involved) if v['review']]
        return dict(methods=[r['id'] for r in cards],cases=list(cases.values()),alerts=changes,
                    via_evolution=[r['id'] for r in cards if not self.keys(r)&selected],
                    revisions=review,conflicts=[w for w in self.warnings if w['study'] in involved or w['method'] in involved],
                    notice='历史提醒只限已收录的适用域。逐项核对量词、结论方向、定义和证据版本。')

    def leads(self, key, query):
        for a,b,t,edge in self.edges:
            if t!='定理演化' or (key and key not in (a,b)):
                continue
            row = dict(source=a,target=b,relation=edge.get('relation',''),kind='lead',title=self.records[b]['title'],
                       line=edge.get('line'),sha=edge.get('sha'),study_rev=self.revs.get(b),status=self.records[b]['status'])
            if query in material(row).casefold():
                yield row

    @staticmethod
    def endpoint(key, study):
        # A topic tag can mean context only. In proof filters, require the
        # actual study identifier or a whole family code in that identifier.
        return key==study or (bool(re.fullmatch(r'R\d+',key)) and key in study.split('-'))

    def page(self, key='', query='', mode='', limit=20, offset=0, target=''):
        check(all(isinstance(s,str) for s in (key,query,mode,target)), '请使用文本查询')
        check(0<=limit<=200 and offset>=0 and mode in ('','all','leads','steps',*KINDS), '方法筛选或范围无效')
        key,query,target = key.strip().upper(),query.strip().casefold(),target.strip().upper()
        check(not target or target in self.records, '该版本无可见目标题')
        check(not target or mode!='leads', '演化线索只按单个编号或关键词查询')
        selected = {key,target}
        if mode=='steps':
            rows = []
            for s in self.steps:
                c = self.cards[s['method']]
                if key and key!=s['method'] and not (self.endpoint(key,s['source']) or self.endpoint(key,s['target'])):
                    continue
                if target and not self.endpoint(target,s['target']):
                    continue
                rows.append(s)
            if query:
                exact = [s for s in rows if any(query in (n.casefold(),n.rsplit('.',1)[-1].casefold())
                         for n in (s['tool'],s['caller']))]
                rows = exact or [s for s in rows if query in material(s).casefold()]
            rows.sort(key=lambda s:(s['target'],s['site']['file'],s['site']['line'],s['tool']))
            return dict(total=len(rows),offset=offset,results=rows[offset:offset+limit],catalog_sha=self.version,
                counts=dict(Counter(s['kind'] for s in rows)),count_unit='按已核对调用步骤计，跨研究与同项分列。',
                match_mode='declaration' if query and exact else 'text' if query else 'id',
                targets=len({s['target'] for s in rows}),warnings=self.warnings,
                preflight=self.guard(selected),followups=[],notice=NOTICE)
        rows = []
        if mode=='leads':
            rows = list(self.leads(key,query))
        else:
            leads = self.incoming({key})
            for card in self.cards.values():
                keys = self.keys(card)
                via = leads.get(card['source'],[]) if key and key not in keys else []
                if (key and key not in keys and not via) or (query and query not in material(card).casefold()):
                    continue
                focus = target or (key if key not in {card['id'],card['source'],*card['topics']} else '')
                matches = [u for u in card['uses'] if not focus or u['target']==focus or focus in u['topics']]
                if mode in ('proof','internal','external'):
                    if key and key!=card['id'] and not self.endpoint(key,card['source']):
                        matches=[u for u in matches if self.endpoint(key,u['target'])]
                    if target:
                        matches=[u for u in matches if self.endpoint(target,u['target'])]
                if mode and mode!='all' and not any(u['kind']==mode for u in matches):
                    continue
                row = dict(card,via_evolution=via,matched_uses=[i for i,u in enumerate(card['uses']) if u in matches])
                if target:
                    state = ('obstruction' if any(u['kind']=='blocked' for u in matches) else
                             'documented' if target in card['checked_targets'] else
                             'related' if matches else 'unverified')
                    row['transfer'] = dict(target=target,matches=[u['kind'] for u in matches],
                        status=state,unverified=[] if state=='documented' else card['requires'],
                        missing=list(dict.fromkeys(x for u in matches for x in u['missing'])),
                        check=card['requires'],exact_proof=target in card['checked_targets'],
                        notice='仅目标原件中已核对的具体使用有效。其他情形逐条补证，包括未列出的隐含前提。')
                rows.append(row)
                if key or query or target:
                    selected.update([card['id'],card['source']])
            if key:
                rows.sort(key=lambda c:(bool(c['via_evolution']),key not in {c['id'],c['source'],*c['topics']}))
        totals = Counter(c['uses'][i]['kind'] for c in rows for i in c.get('matched_uses',[]))
        return dict(total=len(rows),offset=offset,results=rows[offset:offset+limit],catalog_sha=self.version,
                    counts=dict(totals),count_unit='按本次源题或目标匹配的应用记录计。卡内其他对照只作背景。',
                    preflight=self.guard(selected),followups=list(self.related(selected)) if key or target else [],
                    warnings=self.warnings,notice=NOTICE)
