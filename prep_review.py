"""Topic-scoped reading order for MathAtlas prep, without running AgentAtlas or changing records."""
import json,re
def topic_context(db,query,records,ideas,limit):
    topic=query.strip().upper()
    if not re.fullmatch(r'(?:R\d{1,3}|[AF]-[A-Z0-9_-]+)',topic):return records,ideas
    raw={k:json.loads(s) for k,s in db.execute('select id,doc from studies order by rowid')}
    if topic not in raw:return records,ideas
    direct={}
    for src,dst in db.execute("select src,dst from edges where kind in ('定理演化','研究承接') order by dst"):
        if dst in raw and dst!=src:direct.setdefault(src,set()).add(dst)
    related=[k for k,v in raw.items() if k.startswith('A-') and
            (topic in k.split('-') or topic in v.get('tags',[]) or k in direct.get(topic,()))]
    order={k:i for i,k in enumerate(raw)}
    def priority(k):
        v=raw[k]
        return (v.get('date') or '',bool(re.search('修订|更正|勘误',v['status']+v['title'])),order[k])
    slots=0 if limit<2 else min(3,max(1,limit-3))
    chosen=[raw[topic]]+[raw[k] for k in sorted(related,key=priority,reverse=True)[:slots]]
    seen={r['id'] for r in chosen}
    final=list({x['id']:x for x in chosen+[r for r in records if r['id'] not in seen]}.values())[:limit]
    annotated=[]
    for i in ideas:
        ids=sorted(direct.get(i['study'],()),key=priority,reverse=True)
        annotated.append(dict(i,check_successors=ids[:4],follow_count=len(ids)) if ids else i)
    return final,annotated
