"""CLI-only projections of already checked pages. No lookups, cache or writes.

Keep this file identical in MathAtlas and AgentAtlas. Full pages remain the
source of evidence. Project after expansion so stale/isolated rows stay safe.
"""


def pick(row, fields):
    return {k: row[k] for k in fields.split() if k in row}


def omit(row, fields):
    drop = set(fields.split())
    return {k: v for k, v in row.items() if k not in drop}


def location(row):
    return pick(row, 'study file line end end_line lean name caller_line match flags risks')


def step(row):
    # 'study' is weaker than an exact tool/caller match. Keep it explicit.
    out = omit(row, 'title topics')
    for name in ('site', 'source_ref'):
        if name in row:
            out[name] = location(row[name])
    return out


def tool(row):
    out = omit(row, 'pin main reported_title verification summary')
    if 'entry' in row:
        e = row['entry']
        out['entry'] = dict(location(e), **pick(e, 'signature validation'))
        if e.get('same_source'):
            out['entry']['same_source_count'] = len(e['same_source'])
    if 'passage' in row:
        out['passage'] = location(row['passage'])
    if 'portable' in row:
        out['portable'] = pick(row['portable'], 'name lean imports')
    for field in ('checked_entries', 'additional_entries'):
        if field in row:
            out[field] = [dict(location(e), **pick(e, 'purpose')) for e in row[field]]
    if 'steps' in row:
        out['steps'] = [step(s) for s in row['steps']]
    return out


def evidence(row):
    out = omit(row, 'record_sha verification')
    if 'evidence' in row:
        out['evidence'] = [location(e) for e in row['evidence']]
    if 'steps' in row:
        out['steps'] = [step(s) for s in row['steps']]
    return out


def method(row):
    if 'site' in row:
        return step(row)
    if 'uses' not in row:  # evolution leads
        return row
    # Keep every use in order. matched_uses contains indices into this list.
    return dict(evidence(row), uses=[evidence(u) for u in row['uses']])


def short_review(row):
    if 'freshness' not in row:
        return row
    f=omit(row['freshness'],'review path')
    if 'evidence' in f:
        f['evidence']=pick(f['evidence'],'study file line end')
    return dict(row,freshness=f)


def agenda(row):
    return short_review(omit(row, 'doc quote'))


def questions(page):
    out = dict(page)
    out['results'] = [omit(evidence(r), 'excerpt') if 'evidence' in r else agenda(r)
                      for r in page['results']]
    preview = page.get('agenda_preview', [])
    if 'agenda_preview' in page:
        out['agenda_preview'] = [agenda(r) for r in preview]
    if 'recent' in page:
        recent = dict(page['recent'])
        # Revisions remain in recent.revisions. Keep predecessor/successor IDs
        # for navigation, but do not repeat every incident edge and its text.
        recent['studies'] = [dict(omit(s, 'questions relations revisions'),
                                  revisions=[pick(r, 'id via') for r in s.get('revisions', [])])
                             for s in recent['studies']]
        recent['gaps'] = [{'agenda_ref': g['id']} if g in preview else agenda(g) for g in recent['gaps']]
        out['recent'] = recent
    return out


def discovery(row):
    # Full signatures retain quantifiers. Never elide remaining obligations,
    # collision/definition checks, blocked states, or the proof flag.
    return dict(row, steps=[omit(s, 'binders code_hash sha verification') for s in row['steps']])


def page_view(op, page):
    """No change to result count, order, pagination, validation or snapshot."""
    if op == 'checks':
        return page  # retain the complete receipt, only minify its JSON
    if op == 'questions':
        out = questions(page)
    else:
        project = {'tools': tool, 'methods': method, 'discover': discovery}[op]
        out = dict(page, results=[project(r) for r in page['results']])

    # A counterexample can recur in many cards and preflights. Only reference
    # exact repeats, never merge different versions sharing an ID.
    seen = {}

    def cases(row):
        if 'cases' not in row:
            return row
        items = []
        for c in row['cases']:
            key = c.get('id')
            if key and seen.get(key) == c:
                items.append({'case_ref': key})
            else:
                if key:
                    # An ID collision makes later references ambiguous.
                    seen[key] = None if key in seen else c
                items.append(pick(c, 'id study title statement scope line'))
        return dict(row, cases=items)

    for k in ('preflight', 'method_preflight'):
        if k in out:
            out[k] = cases(out[k])
    rows = []
    for r in out['results']:
        row = cases(r)
        if 'method_preflight' in row:
            row = dict(row, method_preflight=cases(row['method_preflight']))
        rows.append(row)
    out['results'] = rows
    out['_view'] = '精简索引，核证请去掉 --compact 查完整证据。'
    return out
