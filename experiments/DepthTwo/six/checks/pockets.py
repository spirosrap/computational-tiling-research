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
def motif(P,pattern,prep):
 tiles=[image(g,P)for g in pattern]
 X=set(P)
 for T in tiles:assert X.isdisjoint(T);X.update(T)
 H=halo(P)-X
 trial=Covers(P,H,X,prep)
 assert next(trial.enum(),None)is None
 return trial.total
