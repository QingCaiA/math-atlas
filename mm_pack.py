"""Verify the small companion pack before using its rules."""
from pathlib import Path
from functools import lru_cache
import json, hashlib, re

PIN='b7834d1bd90ef5b7a72dc360c1781c754f43cfd621fc03237f834746deba9fe2'
BASE_PIN='1842a05066612faf3207bc2474bf8e567fb1710c0deced145f03681b4386cca2'

@lru_cache(maxsize=1)
def _parse(raw):
    if hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError('扩展包摘要不符，请复核')
    p=json.loads(raw)
    if p.get('format')!=1 or p.get('base')!=BASE_PIN:
        raise ValueError('扩展包基线不符')
    p['by_id']={x['id']:x for x in p['cards']}
    return p

def pack(root,base_digest):
    if base_digest!=BASE_PIN:raise ValueError('外部基线变化，扩展包须复核')
    return _parse((Path(root)/'external4'/'index.json').read_bytes())

def logic(root):
    data=pack(root,hashlib.sha256((Path(root)/'index.json').read_bytes()).hexdigest())
    patterns=[];schema={}
    for m in data['cards']:
        if m['kind']!='method':continue
        demo=m['demo']
        ty=demo['types']['实例']
        def pattern(atom):
            name=atom.split()[0]
            if schema.setdefault(name,[ty])!=[ty]:
                raise ValueError('扩展签名冲突')
            return name+' ?ctx'
        out=pattern(demo['goals'][0])
        terms=[pattern(v) for v in m['requires']]
        ref=data['by_id'][m['parent']]
        patterns.append((out,terms,ref))
    return schema,patterns

def suggestions(data,q,title):
    terms=(q+' '+title).casefold()
    return [c['id'] for c in data['cards'] if c['kind']=='lean'
            and c.get('keywords','').casefold() in terms]
