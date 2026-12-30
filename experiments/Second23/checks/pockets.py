"""Holes in partial configurations, relative to one simultaneous projection."""
from obstruction import *
def cavities(X):
 a,b,_=zip(*X)
 free=set(product(range(min(a)-1,max(a)+2),range(min(b)-1,max(b)+2),(0,1)))-X
 voids=[]
 outside=min(free)
 while free:
  q=[free.pop()]
  for u in q:
   for t in edge(u)&free:
    free.remove(t);q.append(t)
  if outside not in q:voids.append(frozenset(q))
 return sorted(voids,key=lambda s:(len(s),min(s)))
def admits(R,oriented):
 if len(R)<len(oriented[0][1]):return False
 for _,Q in oriented:
  i,j,k=min(Q)
  for a,b,d in R:
   if d==k and all((a+x-i,b+y-j,t)in R for x,y,t in Q):return True
 return False
def isolated(P,W):
 odd=[image(g,P) for g in W if not even(g)]
 return all(not (points(t)&points(v)) for t,v in combinations(odd,2))
def void_rule(P,W,X,kind,depth,core,prepared):
 assert kind in (2,3,4)
 if kind==2:
  assert all(map(even,W))
  return min(len(v)for v in cavities(X)if len(v)%len(P)or len(v)==len(P) and not admits(v,prepared))
 assert isolated(P,W)
 if kind==4:
  return min(len(v)for v in cavities(X)if not admits(v,prepared))
 assert I in core and all(map(even,core))
 old={I};z={I}
 for j in range(depth):
  assert old<=core
  for g in z:assert halo(image(g,P))<=X
  V=set().union(*(points(image(g,P))for g in z))
  z={g for g in W-old if V&points(image(g,P))}
  if j==depth-1:assert old==core
  old|=z
 assert old==W and has_hole(X)
 return len(cavities(X))
def motif(P,pattern,prep):
 tiles=[image(g,P)for g in pattern]
 X=set(P)
 for T in tiles:assert X.isdisjoint(T);X.update(T)
 H=halo(P)-X
 trial=Covers(P,H,X,prep)
 assert next(trial.enum(),None)is None
 return trial.total
