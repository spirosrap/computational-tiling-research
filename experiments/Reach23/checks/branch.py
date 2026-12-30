"""Check a directed acyclic derivation. Each premise has mandatory
registered copies at distance <=3 and optional fixed half-mesh blockers.
All positions are absolute, in the rooted doubled frame. No SAT package."""
from fourth import *
from pockets import *
def refute(A,L,cert,depth=4,roots=None,strict=False,registered=False,forbid=None,quota=None):
 assert depth in (2,3,4)
 assert not A.odd and L[depth-2] and len({norm(image(m+(0,0),A.P))for m in M})==12
 positions,groups=cert
 poses=[pose(g)for g in positions];assert len(set(poses))==len(poses)
 if registered:assert all(map(even,poses))
 H=sorted(A.halo);oriented=fresh(A.P)
 tall=Counter();used=set()
 @cache
 def local(pattern):
  tall['patterns']+=1
  t=motif(A.P,pattern,oriented)
  tall['cover nodes']+=t
 @cache
 def outer(index):
  # Every possible disjoint whole tile covering this specific microtriangle
  # in the coordinate frame of the pivot. A.P is asymmetric.
  assert 0<=index<len(H)
  return tuple(g for g in align(A.P,{H[index]},A.P,oriented).values()if not registered or even(g))
 if roots is None:roots=list(inds(L[depth-2]))
 assert [r for r,_ in groups]==list(roots) and all(0<=r<len(A.S)and (L[depth-2]>>r)&1 for r in roots)
 for root,rows in groups:
  assert type(root)is int and rows
  ring={A.F[p]for p in A.S[root]}
  reject=None if forbid is None else pose(forbid[root])
  if reject:assert not even(reject)
  tall['roots']+=1
  known=[];links=[]
  for i,(kind,codes,number,arcs)in enumerate(rows):
   assert type(kind)is int and kind<=4
   assert type(number)is int and 0<number<=len(codes)
   assert all(type(z)is int and 0<=z<len(poses) for z in codes)
   assert all(type(z)is int and z>=0 for z in arcs)
   used.update(codes)
   seq=[poses[z]for z in codes]
   c=seq[0];core=set(seq[:number]);W=set(seq)
   assert len(W)==len(seq)and all(map(even,core))
   assert reject not in W and (quota is None or sum(not even(g)for g in W)<=quota)
   X=set()
   for g in W:
    T=image(g,A.P);assert X.isdisjoint(T);X.update(T)
   tall['clauses']+=1
   edges=[]
   def consumes(j,new,inner):
    assert 0<=j<i
    U,V=known[j]
    assert U<=W|new and V<=core|inner
    edges.append(j)
    tall['edges']+=1
   if kind in (2,3,4):
    assert not arcs and strict
    size=void_rule(A.P,W,X,kind,depth,core,oriented)
    tall['hole rule '+str(kind)]+=1
    tall['hole size '+str(kind)]+=size
   elif kind==1:
    assert not arcs
    local(tuple(sorted(relative(c,g)for g in W if g!=c)))
    tall['local']+=1
   elif kind==0:
    assert depth>=3 and c!=I and W==core and len(arcs)%2==0
    # If the center is outside the first ring it needs an actual
    # contact to that fixed ring to justify the K2 requirement.
    if c in ring:live=L[depth-3]
    else:
     assert depth==4 and any(image(relative(g,c),A.P)&A.halo for g in ring)
     live=L[0]
    for g in W-{c}:live&=A.restrict(image(relative(c,g),A.P))
    assert arcs[::2]==list(inds(live))
    for state,j in zip(arcs[::2],arcs[1::2]):
     new={action(c,A.F[q])for q in A.S[state]}
     consumes(j,new,new)
    tall['menus']+=1
    if not arcs:tall['empty menus']+=1
   else:
    opts={action(c,g)for g in outer(-1-kind)if image(action(c,g),A.P).isdisjoint(X)}
    opts.discard(reject)
    if quota is not None and sum(not even(g)for g in W)==quota:opts={g for g in opts if even(g)}
    target=tri(c,H[-1-kind]);assert target not in X
    for j in arcs:
     assert j<i
     # Each remaining branch is named by the extra pose that its
     # child requires. It is a blocker, never assumed to be saturated.
     new=known[j][0]-W
     assert len(new)==1 and new<=opts
     opts-=new
     consumes(j,new,set())
    assert not opts
    tall['rows']+=1
    if not arcs:tall['empty rows']+=1
   known.append((W,core));links.append(edges)
  assert known[-1][0]<=ring|{I}
  reachable={len(rows)-1}
  for i in reversed(range(len(rows))):
   assert i in reachable
   reachable.update(links[i])
 assert used==set(range(len(poses)))
 tall['poses']=len(poses)
 local.cache_clear();outer.cache_clear()
 return dict(sorted(tall.items()))
