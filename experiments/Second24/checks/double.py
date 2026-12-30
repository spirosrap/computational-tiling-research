"""Verify conditional deductions for a registered first ring. A premise
consists of fixed rounded bodies and a subset of them known saturated.
We identify geometric images, including when the tile has symmetry."""
from fourth import *
from pockets import *

def midpoint_links(P,base,odd):
 # At any such point the actual incident copies must have a common
 # translation class, since an open unit side has at most one break.
 mids={p for g in base for p in points(image(g,P))if (p[0]|p[1])&1}
 pts={g:points(image(g,P))for g in odd}
 edges={g:set()for g in pts}
 for g,h in combinations(pts,2):
  if pts[g]&pts[h]&mids:
   assert even(relative(g,h))
   edges[g].add(h);edges[h].add(g)
 groups={}
 for g in pts:
  if g in groups:continue
  L=[g];groups[g]=g
  for v in L:
   for h in edges[v]:
    if h not in groups:groups[h]=g;L.append(h)
 return groups

def terminal(P,W,X,kind,core,prepared):
 if kind!=3:return void_rule(P,W,X,kind,2,core,prepared)
 # Complete two-ball. A hole survives if every meeting of two odd
 # copies is within one forced translation class.
 assert I in core and all(map(even,core))
 assert all(halo(image(g,P))<=X for g in core)
 V=points(P);old={g for g in W if V&points(image(g,P))}
 assert old==core
 V=set().union(*(points(image(g,P))for g in core))
 assert all(V&points(image(g,P))for g in W)
 groups=midpoint_links(P,core,[g for g in W if not even(g)])
 for g,h in combinations(groups,2):
  if groups[g]!=groups[h]:
   assert not points(image(g,P))&points(image(h,P))
 assert has_hole(X)
 return len(cavities(X))

def check_dag(A,cert,reject=None,quota=None,phases=None,roots=None):
 P=A.P;H=sorted(halo(P));prep=fresh(P);tall=Counter()
 poses,groups=cert
 maps=[pose(g)for g in poses];used=set()
 assert len(set(maps))==len(maps)
 if roots is None:roots=[i for i in range(len(A.S))if i not in A.odd]
 assert [i for i,_ in groups]==roots
 ban=set()if reject is None else {image(pose(g),P)for g in reject}
 def par(g):return 2*(g[4]%2)+g[5]%2
 @cache
 def local(pattern):
  tall['patterns']+=1
  tall['cover nodes']+=motif(P,pattern,prep)
 @cache
 def angles(id):
  assert 0<=id<len(H)
  return list(align(P,{H[id]},P,prep).values())
 for i,seq in groups:
  assert type(i)is int and seq and i not in A.odd
  ring={P}|{image(A.F[q],P)for q in A.S[i]}
  established=[];tall['roots']+=1
  for u,(kind,indices,n,arcs)in enumerate(seq):
   assert type(kind)is int and (kind in (1,2,3,4)or kind<0)
   assert type(n)is int and 1<=n<=len(indices)
   assert all(type(j)is int and 0<=j<len(maps)for j in indices)
   assert all(type(j)is int and 0<=j<u for j in arcs)
   used.update(indices);G=[maps[j]for j in indices]
   c=G[0];core=set(G[:n]);assert all(map(even,core))
   Y=set();W=set()
   for g in G:
    t=image(g,P);assert Y.isdisjoint(t);Y.update(t);W.add(t)
   m=sum(not even(g)for g in G)
   assert not ban&W and (quota is None or m<=quota)
   if phases is not None:assert all(not par(g)or par(g)in phases for g in G)
   sat={image(g,P)for g in core}
   tall['clauses']+=1
   if kind in (2,3,4):
    assert not arcs
    terminal(P,G,Y,kind,core,prep)
    tall['hole rule '+str(kind)]+=1
   elif kind==1:
    assert not arcs
    local(tuple(sorted(relative(c,g)for g in G if g!=c)))
    tall['local']+=1
   else:
    j=-1-kind
    opts=set()
    for g in angles(j):
     h=action(c,g);q=image(h,P)
     if q in ban or not q.isdisjoint(Y):continue
     if quota is not None and m==quota and not even(h):continue
     if phases is not None and par(h) and par(h)not in phases:continue
     opts.add(q)
    assert tri(c,H[j])not in Y
    if not opts:tall['empty rows']+=1
    for a in arcs:
     visited,prior=established[a]
     assert prior<=sat
     extra=visited-W
     assert len(extra)==1 and extra<=opts
     opts-=extra
    assert not opts
    tall['rows']+=1;tall['edges']+=len(arcs)
   established.append((W,sat))
  assert established[-1][0]<=ring
  live={len(seq)-1}
  for j in reversed(range(len(seq))):
   assert j in live
   live.update(seq[j][-1])
 assert used==set(range(len(maps)))
 local.cache_clear();angles.cache_clear()
 return tall
