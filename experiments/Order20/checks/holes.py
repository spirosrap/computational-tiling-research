"""A bounded uncovered component behind fixed bodies cannot be changed by sliding the rest."""
from fourth import *

def permanent(F,area):
 # Search edge-adjacent open components beside the stationary union.
 # A component reaching the tile area is of no use here.
 starts=set().union(*(edge(t) for t in F))-F
 large=set()
 for c in sorted(starts):
  if c in large:continue
  seen={c};todo=[c];skip=False
  for t in todo:
   for u in edge(t)-F-seen:
    if u in large:skip=True;break
    todo.append(u);seen.add(u)
   if skip or len(seen)>=area:break
  if not skip and len(seen)<area:return min(seen),len(seen)
  large.update(seen)
 return None

def verify_closed(P,k,maps,prepared=None):
 assert intseq([k],1)and 1<=k<=len(maps)
 tiles=[];X=set()
 for g in maps:
  assert even(pose(g));T=image(tuple(g),P)
  assert not T&X;tiles.append(T);X.update(T)
 H=halo(set().union(*tiles[:k]))-X
 A=Covers(P,H,X,prepared);stats=Counter();sizes=Counter()
 def visit(rem,free,F):
  stats['nodes']+=1
  sealed=permanent(F,len(P))
  if sealed is not None:
   sizes[sealed[1]]+=1;return
  assert rem
  legal=min((A.rows[i]&free for i in inds(rem)),key=int.bit_count)
  if not legal:stats['empty']+=1;return
  for i in inds(legal):
   stable=even(A.maps[i])
   stats['odd']+=not stable
   visit(rem^A.hits[i],free&~A.ban[i],F|A.T[i] if stable else F)
 visit((1<<len(H))-1,(1<<len(A.T))-1,X)
 return [len(H),len(A.T),stats['nodes'],stats['empty'],stats['odd'],[list(t)for t in sorted(sizes.items())]]

def holes(X):
 # All actual bounded components in a padded box for reporting the size profile.
 x,y,z=zip(*X);a,b,c,d=min(x)-1,max(x)+1,min(y)-1,max(y)+1
 U=set(product(range(a,b+1),range(c,d+1),range(2)))-X
 result=[]
 while U:
  T=[min(U)];U.remove(T[0]);outside=False
  for t in T:
   if t[0]in(a,b)or t[1]in(c,d):outside=True
   for u in edge(t)&U:U.remove(u);T.append(u)
  if not outside:result.append([list(t)for t in sorted(T)])
 return sorted(result)
