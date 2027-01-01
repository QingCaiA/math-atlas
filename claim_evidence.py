"""Check local anchors for incrementally registered claims, never their mathematical validity."""
import hashlib
import json
import ntpath
from collections import defaultdict
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import zlib

import lean_index


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(item, required, optional):
    require(isinstance(item, dict) and required <= item.keys() <= required | optional,
            '检查子主张、证据或外部引用的字段')
    for key in item.keys() - {'evidence', 'line', 'end_line'}:
        require(isinstance(item[key], str) and item[key].strip(), '需要非空文本 ' + key)


def entries(record, key, required, optional):
    rows = record.get(key, [])
    require(isinstance(rows, list), key + ' 需要列表')
    seen = set()
    for row in rows:
        fields(row, required, optional)
        tag = row['id']
        require(re.fullmatch(r'[\w][\w.-]{0,79}', tag) and tag not in seen,
                key + ' 的编号需简短且在本卡内唯一')
        seen.add(tag)
    return rows


def check_registration(record, validate_path):
    """Mutate only the new registration, after normalizing its sources and roots."""
    references = entries(record, 'external_refs', {'id', 'title'}, {'version', 'locator', 'url'})
    refs = {ref['id'] for ref in references}
    for ref in references:
        if 'url' in ref:
            url = urlsplit(ref['url'])
            require(url.scheme in ('https', 'http') and url.hostname and url.username is None
                    and not re.search(r'[\s\\]', ref['url']), '引用地址须为不含登录信息的公开网页地址')
    claims = entries(record, 'main_claims', {'id','name','statement','scope','evidence'}, {'remaining'})
    if not claims:
        return
    # Resolve evidence only after matching the normalized inputs of this registration.
    allowed = {Path(p): p for p in record['sources'] + lean_index.leanpaths(record)}
    cache = {}
    for claim in claims:
        require(isinstance(claim['evidence'], list) and claim['evidence'], '每条子主张至少需要一处证据定位')
        for e in claim['evidence']:
            fields(e, {'kind','source','line'}, {'end_line','declaration','note','ref','sha','code_hash'})
            kind = e['kind']
            require(kind in ('lean','paper','finite','external','receipt'), '未知的证据类别')
            require((kind == 'external' and e.get('ref') in refs) or
                    (kind != 'external' and 'ref' not in e), 'external 需指向同一卡片的外部引用')
            file = Path(validate_path(e['source']))
            require(file in allowed, '证据必须取自本次 sources 或已收录的 Lean 源码')
            source = allowed[file]
            suffix = file.suffix.lower()
            require(suffix in ('.lean','.md','.tex','.txt','.csv'), '行号需指向已登记的文本，PDF 请用文稿中的引用行')
            require((kind == 'lean') == (suffix == '.lean'), 'Lean 声明与文稿证据请分开定位')
            if source not in cache:
                data = Path(source).read_bytes()
                text = data.decode('utf-8-sig')
                declarations = {}
                if kind == 'lean':
                    for row in lean_index.scan(text):
                        if row[1] in ('theorem','lemma'):
                            declarations[row[0]] = (row[3], row[5])
                cache[source] = hashlib.sha256(data).hexdigest(), text.splitlines(), declarations
            sha, lines, declarations = cache[source]
            require(e.get('sha', sha) == sha, '引用的文件版本不符')
            start = e['line']
            end = e.get('end_line', start)
            require(type(start) is int and type(end) is int and 1 <= start <= end <= len(lines)
                    and any(line.strip() for line in lines[start-1:end]), '证据行为空或越界')
            if kind == 'lean':
                require(start in declarations, 'Lean 位置应为可索引的 theorem 或 lemma 声明首行')
                name, code = declarations[start]
                require(e.get('declaration', name) == name and e.get('code_hash', code) == code,
                        'Lean 声明完整名或摘要不符')
                e.update(declaration=name, code_hash=code)
            else:
                require('declaration' not in e and 'code_hash' not in e, '仅 Lean 证据接受声明信息')
            e.update(source=source, sha=sha)


def project(db, record, registering=False):
    """Compare the just-archived bytes with immutable registration pins on every rebuild."""
    for claim in record.get('main_claims', []):
        for e in claim.get('evidence', []):
            key = (record['id'], e['source'])
            file = db.execute('select digest from files where study=? and path=?', key).fetchone()
            status = 'missing' if not file else 'stale' if file[0] != e['sha'] else 'located'
            if status == 'located' and e['kind'] == 'lean':
                indexed = db.execute('''select 1 from decls where study=? and path=? and line=?
                    and qualified=? and code_hash=? and kind in ('theorem','lemma')''',
                    (*key, e['line'], e['declaration'], e['code_hash'])).fetchone()
                if not indexed:
                    status = 'stale'
            if registering:
                require(status == 'located', '登记过程中证据变更或缺少唯一索引，请复查 ' + claim['id'])
            e['anchor_state'] = status


def archived_lines(db, files, sha):
    if sha not in files:
        row = db.execute('select encoded from blobs where digest=?', (sha,)).fetchone()
        require(row, '缺少快照原件')
        content = zlib.decompress(row[0])
        require(hashlib.sha256(content).hexdigest() == sha, '来源摘要校验失败')
        files[sha] = content.decode('utf-8-sig', errors='replace').splitlines()
    return files[sha]


LINK = re.compile(r'\[([^\[\]\r\n]+)\]\(([^()\r\n]+)\)')
SKIP_FILE = re.compile(r'原始对话|聊天|会话清单|私密|密钥|凭据|原始交互|提示词|隐藏题|secret|password|transcript|credentials|\.env|private[_-]?data', re.I)


def candidates(db, record, files, local_paths=False):
    """Resolve Markdown labels within this study's snapshot only. Never dereference a link."""
    first = next(iter(record.get('sources', [])), '')
    if not first.lower().endswith(('.md','.markdown')) or SKIP_FILE.search(ntpath.basename(first)):
        return []
    key = record['id']
    paths = dict(db.execute('select path,digest from files where study=?', (key,)))
    if first not in paths:
        return []
    targets, names = defaultdict(list), defaultdict(list)
    for p in paths:
        if p.lower().endswith('.lean') and not SKIP_FILE.search(ntpath.basename(p)):
            targets[ntpath.normcase(ntpath.normpath(p))].append(p)
    if not targets:
        return []
    for p, short, name, line, code in db.execute(
            "select path,name,qualified,line,code_hash from decls where study=? and kind in ('theorem','lemma')",
            (key,)):
        for label in {short, name}:
            names[p,label].append((name,line,code))
    hits = []
    for i, text in enumerate(archived_lines(db, files, paths[first]), 1):
        for m in LINK.finditer(text):
            href = unquote(m[2].split('#')[0].split('?')[0].strip().strip('<>'))
            if not href.lower().endswith('.lean') or ':' in href or ntpath.isabs(href) or any(ord(c)<32 for c in href):
                continue
            dest = ntpath.normcase(ntpath.normpath(ntpath.join(ntpath.dirname(first),href)))
            if len(targets.get(dest, [])) != 1:
                continue
            p = targets[dest][0]
            label = m[1].strip().strip('`')
            matches = names.get((p,label), [])
            if len(matches) != 1:
                continue
            name, line, code = matches[0]
            require(1 <= line <= len(archived_lines(db, files, paths[p])), '声明位置超出快照文件范围')
            hits.append(dict(origin='candidate',source_file=ntpath.basename(first),source_sha=paths[first],
                             line=i,label=label,file=ntpath.basename(p),sha=paths[p],target_line=line,
                             declaration=name,code_hash=code))
            if local_paths:
                hits[-1]['target_path']=p
    return hits


def trace(db, key, target=''):
    """Read a scoped excerpt only from the archived, checksum-bound source."""
    found = db.execute('select doc from studies where id=?', (key,)).fetchone()
    require(found, '找不到这个研究编号')
    record = json.loads(found[0])
    claims = [c for c in record.get('main_claims', []) if record.get('custom')
              and c.get('evidence') and (not target or target == c.get('id'))]
    require(not target or claims, '本登记中找不到该子主张')
    project(db, {'id':key, 'main_claims':claims})
    files = {}
    for claim in claims:
        for e in claim['evidence']:
            if e['anchor_state'] != 'located':
                continue
            sha = e['sha']
            lines = archived_lines(db, files, sha)
            start, end = e['line'], e.get('end_line', e['line'])
            excerpt = '\n'.join(lines[start-1:min(end, start+29)])
            e.update(excerpt=excerpt[:3000], truncated=end >= start+30 or len(excerpt)>3000)
    return dict(study=key, title=record['title'], main_claims=claims,
                candidates=[] if target else candidates(db, record, files),
                agentatlas_query=['query','reviewpack','--id',key],
                external_refs=record.get('external_refs', []),
                notice='候选仅表示主文链接文字匹配，未审核数学对应关系。'+('位置和文件版本只供核对，不能据此判断证明有效。' if claims else
                        '未分列登记证据。用 MathAtlas 的 detail 查看原登记，或在 AgentAtlas 运行 atlas.py query reviewpack --id '+key+' 核对候选定位与附件。'))
