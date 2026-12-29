"""Exact local proof with no compiled code. All positions in this
module use ONE physical frame for the whole patch. Unit for a registered
test and doubled for the Euclidean projection."""
from pockets import *
from functools import cache
class Local:
 def __init__(self,T,half):
  self.T=T;self.half=half
  H=halo(T);a=align(T,H,T)
  self.tile=sorted(a,key=sorted)
  self.g=[a[q]for q in self.tile]
  self.inv=[inverse(g)for g in self.g]
  self.index={q:j for j,q in enumerate(self.tile)}
  self.all=(1<<len(a))-1
  self.H=sorted(H);self.rows=[];self.hit=[]
  occ=defaultdict(int)
  for j,q in enumerate(self.tile):
   for t in q:occ[t]|=1<<j
   self.hit.append(mask(i for i,t in enumerate(self.H)if t in q))
   assert self.hit[-1]
  self.occ=occ
  self.rows=[occ[t]for t in self.H]
  self.cover=(1<<len(H))-1
  self.ban=[self.conflict(q) for q in self.tile]
  self.stats=Counter();self.L={}
 def conflict(self,q):
  z=0
  for t in q:z|=self.occ[t]
  return z
 def choose(self,N,D):
  return min((D&self.rows[i]for i in inds(N)),key=int.bit_count)
 def extend(self,N,D):
  self.stats['individual nodes']+=1
  if not N:return True
  for i in inds(self.choose(N,D)):
   if self.extend(N^self.hit[i],D&~self.ban[i]):return True
  return False
 def allow(self,c,p):
  tag=c,p
  if tag in self.L:return self.L[tag]
  q=self.T if p<0 else self.tile[p]
  z=image(self.inv[c],q)
  # If z is itself available it must remain selectable.
  code=self.index.get(z)
  if code is None:r=self.all&~self.conflict(z)
  else:r=(self.all&~self.ban[code])|(1<<code)
  self.L[tag]=r;return r
 def necessary(self):
  @cache
  def exists(r):return self.extend(self.cover,r)
  def dfs(N,D,chosen,local):
   self.stats['root nodes']+=1
   if not N:
    yield tuple(sorted(chosen));return
   for i in inds(self.choose(N,D)):
    cand={}
    if not self.half or even(self.g[i]):
     z=self.allow(i,-1)
     for p in chosen:z&=self.allow(i,p)
     if not exists(z):continue
     cand[i]=z
    for c,r in local.items():
     z=r&self.allow(c,i)
     if not exists(z):break
     cand[c]=z
    else:
     yield from dfs(N^self.hit[i],D&~self.ban[i],chosen+[i],cand)
  L=sorted(dfs(self.cover,self.all,[],{}));exists.cache_clear()
  assert len(set(L))==len(L)
  return L
 def third(self,L):
  whole=[mask(s)for s in L]
  gaps=[]
  for j,s in enumerate(L):
   empty=[]
   for q in s:
    r=self.allow(q,-1)
    for p in s:
     if p!=q:r&=self.allow(q,p)
    if not any(z&~r==0 for z in whole):empty.append(q)
   gaps.append(empty)
  return gaps
 def exported(self,L):
  return [[self.g[i]for i in s]for s in L]
