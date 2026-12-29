"""Reusable first-order fragments; all names live in a single caller-defined scope."""
import json,re,sys
if __package__:
 from .proofpaths import ROOT,solve,sha
else:
 from proofpaths import ROOT,solve,sha
PATTERNS=[
 ('bij ?A ?f',['endo ?A ?f','finite ?A','inj ?A ?f'],'Finite.injective_iff_bijective'),
 ('bij ?A ?f',['endo ?A ?f','finite ?A','surj ?A ?f'],'Finite.surjective_iff_bijective'),
 ('inj ?A ?f',['left_inverse ?A ?f'],'Function.LeftInverse.injective'),
 ('surj ?A ?f',['right_inverse ?A ?f'],'Function.RightInverse.surjective'),
 ('card_le ?S ?T',['finsets ?S ?T','subset ?S ?T'],'Finset.card_le_card'),
 ('image_le ?S ?f',['image_defined ?S ?f'],'Finset.card_image_le'),
 ('eq_nat ?p ?q',['prime ?p','prime ?q','dvd ?p ?q'],'Nat.prime_dvd_prime_iff_eq'),
 ('dvd ?p ?q',['prime ?p','dvd_pow ?p ?q ?n'],'Nat.Prime.dvd_of_dvd_pow'),
 ('reduce_nat ?f ?a',['periodic_nat ?f ?a'],'Function.Periodic.map_mod_nat'),
 ('pow_mod ?a ?b ?n ?m',['mod ?a ?b ?n'],'Nat.ModEq.pow')]
def bind(form,actual,sub):
 f=form.split();v=actual.split()
 if len(f)!=len(v):return
 sub=sub.copy()
 for a,b in zip(f,v):
  if a.startswith('?'):
   if sub.setdefault(a,b)!=b:return
  elif a!=b:return
 return sub
def match(problem,root=ROOT):
 given=problem['given'];target=problem['goal']
 if not isinstance(given,list) or len(given)>128 or not all(isinstance(x,str) and re.fullmatch(r'[\w.]+(?: [\w.]+){1,5}',x) for x in [*given,target]):raise ValueError('需要用空格分开的结构化条件')
 cfg=json.loads((root/'proofpaths.json').read_bytes())
 if sha(root/'index.json')!=cfg['index']:raise ValueError('模块版本已变化')
 cards={x['id']:x for x in json.loads((root/'index.json').read_bytes())['cards']}
 rules=[];todo=[target];seen=set()
 while todo:
  g=todo.pop()
  if g in seen:continue
  seen.add(g)
  for head,pre,ref in PATTERNS:
   sub=bind(head,g,{})
   if sub is None:continue
   variants=[sub]
   for f in pre:
    if any(a.startswith('?') and a not in sub for a in f.split()):
     variants=[b for v in variants for x in given if (b:=bind(f,x,v)) is not None]
   for env in variants:
    needs=[' '.join(env.get(x,x) for x in f.split()) for f in pre]
    lean=cards.get('L/'+ref)
    if not lean and not ref.startswith('Function.LeftInverse.') and not ref.startswith('Function.RightInverse.'):raise ValueError(ref)
    rule=dict(needs=needs,out=g,source=ref,substitution=env,signature=lean['body'] if lean else 'Lean 基础接口')
    if rule not in rules:rules.append(rule);todo.extend(needs)
 paths=solve(dict(given=given,goal=target,rules=rules,blocked={}))
 for path in paths:path['steps'].reverse()
 return dict(goal=target,paths=paths,status='符号条件匹配，未调用 Lean。所有标识必须在同一作用域且类型一致。')
if __name__=='__main__':
 print(json.dumps(match(json.loads(sys.stdin.read())),ensure_ascii=False,indent=1))
