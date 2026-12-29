"""Propagate and geometrically refute compatible fourth-layer prefixes."""
from obstruction import *
from functools import cache
@lru_cache(maxsize=600000)
def relative(a,b):return compose(inverse(a),b)
@lru_cache(maxsize=400000)
def action(g,h):return compose(g,h)
def norm(P):
 a,b,_=map(min,zip(*P));return frozenset((x-a,y-b,k)for x,y,k in P)
class Dead:
 def __init__(self,A,motifs,check=verify_motif):
  self.A=A;self.motifs=motifs
  assert not A.odd and len({norm(image(m+(0,0),A.P))for m in M})==12
  occ=defaultdict(int)
  for j,T in enumerate(A.Q):
   for t in T:occ[t]|=A.by[j]
  self.occ=occ
  self.blocks={};self.bits={}
  self.code={g:j for j,g in enumerate(A.F)}
  self.statistics=Counter()
  self.base=[]
  oriented=fresh(A.P)
  for i,(k,maps,metadata) in enumerate(motifs):
   assert list(check(A.P,k,maps,oriented))==metadata
   maps=[pose(g)for g in maps]
   assert maps[0]==I
   for p in maps:
    self.base.append([relative(p,g)for g in maps if g!=p])
  freq=Counter(g for s in self.base for g in s)
  for j,g in enumerate(sorted(freq,key=lambda t:(freq[t],t))):self.bits[g]=1<<j
  for s in self.base:
   b=sum(self.bits[g]for g in s)
   assert b and b.bit_count()==len(s)
   self.blocks.setdefault(b&-b,set()).add(b)
  self.triggers=sum(self.blocks)
 @cache
 def allowed(self,g):
  A=self.A
  if g in self.code:return A.by[self.code[g]]
  T=image(g,A.P)
  if T&A.halo:return 0
  z=A.all
  for t in T:z&=~self.occ.get(t,0)
  return z
 @cache
 def touches(self,g):return bool(image(g,self.A.P)&self.A.halo)
 def blocked(self,W,new):
  # Every displaced forbidden configuration has at least one newly
  # introduced tile when it first becomes a subset of W.
  if not self.blocks:return False
  bits=self.bits;tr=self.triggers
  for u in new:
   seen=0
   for g in W:seen|=bits.get(relative(u,g),0)
   z=seen&tr
   while z:
    bit=z&-z;z-=bit
    for b in self.blocks[bit]:
     if seen&b==b:return True
  return False
 def close(self,L):
  A=self.A;assert L[2]
  def branch(W,new,domains):
   self.statistics['nodes']+=1
   if self.blocked(W,new):
    self.statistics['local']+=1;return
   choices={}
   for center,z0 in domains.items():
    z=z0
    for g in (W if center in new else new):
     if center!=g:z&=self.allowed(relative(center,g))
     if not z:
      self.statistics['empty']+=1;return
    choices[center]=z
   if not choices:raise ValueError('A complete prefix has no contradiction')
   u=min(choices,key=lambda g:(choices[g].bit_count(),g))
   for j in inds(choices.pop(u)):
    added=tuple(action(u,A.F[p])for p in A.S[j] if action(u,A.F[p])not in W)
    more=dict(choices)
    for g in added:
     if u in first or any(self.touches(relative(t,g))for t in first):
      more[g]=L[0]
    branch(W+added,added,more)
  rows=[]
  for i in inds(L[2]):
   self.statistics.clear()
   first=tuple(A.F[p]for p in A.S[i])
   W=(I,)+first
   branch(W,W,dict.fromkeys(first,L[1]))
   rows.append([i,*[self.statistics[t]for t in ('nodes','empty','local')]])
  self.allowed.cache_clear();self.touches.cache_clear()
  return rows
