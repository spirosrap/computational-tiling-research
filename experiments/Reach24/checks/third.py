"""Verify third-layer witnesses and exclusion trees. An offset can create false holes if rounded."""
from obstruction import *
def small(X,c,m):
 assert intseq(c,3)and c[2]in(0,1)
 c=tuple(c);assert c not in X
 seen={c};B=[c]
 for t in B:
  for u in edge(t)-X-seen:
   seen.add(u);B.append(u)
  assert len(seen)<m
 return len(seen)
def proof(A,W,record,strict,tally):
 X=set().union(*W)
 H=halo(X);orients=fresh(A.P)
 def walk(Y,F,node):
  if node=='hole':
   assert strict and Y==F and H<=Y and has_hole(Y)
   tally['full permanent holes']+=1;return
  label,children=node
  if label=='void':
   assert strict
   size=small(F,children,len(A.P));assert size>0
   tally['small permanent holes']+=1;return
  assert intseq(label,3) and tuple(label) in H-Y
  t=tuple(label);opts=align(A.P,{t},Y,orients)
  tally['rows']+=1
  if not opts:tally['empty rows']+=1
  for g,sub in children:
   Q=image(pose(g),A.P)
   h=opts.pop(Q);assert even(g)==even(h)
   if not even(g):tally['odd options']+=1
   walk(Y|Q,F|Q if even(g)else F,sub)
  assert not opts
 walk(X,X,record)
def allcuts(A,L,entries,strict,tally):
 assert not (mask(A.odd)&L[1])
 groups={(i,tuple(tuple(p)for p in z)):record for i,z,record in entries}
 assert len(groups)==len(entries)
 for i in inds(L[1]):
  X=set().union(*A.around(I,i))
  for z,W in A.extend(i,L[0]):
   t=groups.pop((i,z))
   tally['prefixes']+=1
   if t=='first':
    assert has_hole(X);tally['first hole']+=1;continue
   assert all(map(even,W.values()))
   if t=='old':
    assert has_hole(set().union(*W));tally['second hole']+=1;continue
   proof(A,W,t,strict,tally)
 assert not groups
def verifythird(A,L,d,tally):
 if 'strict'in d:
  assert set(d)=={'strict'}
  check_layers(A.P,d['strict'],3)
  return 'strict'
 if 'outer'in d:
  assert set(d)=={'outer','cuts'}
  check_layers(A.P,d['outer'],3,outer=True)
  allcuts(A,L,d['cuts'],True,tally)
  return 'outer only'
 assert set(d)=={'outer_cuts'}
 allcuts(A,L,d['outer_cuts'],False,tally)
 return 'no third'
