"""Whole anchored neighbors, angular rows and simultaneous assignments."""
from geometry import *
class Stars(Body):
 def __init__(self,R,bans=0):
  super().__init__(R,bans)
  self.univ=(1<<len(self.hit))-1
  self.bad=[]
  for j,h in enumerate(self.hit):
   a=0
   for i in indices(h):a|=self.rows[i]
   if j<self.n:
    inv=inverse(self.list[j])
    for k,g in enumerate(self.list):
     if not(a>>k&1) and self.clash(compose(inv,g)):a|=1<<k
   self.bad.append(a)
  self.around=lru_cache(maxsize=150000)(self._around)
  self.fits=cache(self._fits)
  self.bound=Counter()
  self.S=sorted(self.stars())
  assert len(set(self.S))==len(self.S)
  self.withmap=defaultdict(int);self.used=set()
  self.allowed=(1<<len(self.S))-1
  count=0
  for i,S in enumerate(self.S):
   h=self.all
   for j in S:
    h^=self.hit[j];self.withmap[self.list[j]]|=1<<i;self.used.add(self.list[j])
   if h:count+=1
  self.n_tokens=count
  self.support=cache(self._support)
 def _around(self,g):
  if g==I:return self.univ
  if g in self.ids:
   i=self.ids[g];return (self.univ&~self.bad[i])|(1<<i)
  h=inverse(g)
  return self.univ&~mask(i for i,u in enumerate(self.list)if self.clash(compose(h,u)))
 def _fits(self,need,available):
  if not need:return True
  self.bound['check']+=1
  row=min((self.rows[i]&available for i in indices(need)),key=int.bit_count)
  return any(self.fits(need^self.hit[j],available&~self.bad[j])for j in indices(row))
 def stars(self):
  # Projection through two promised layers. Require the actual parent
  # anchor at each neighbor, keeping all other declared blockers.
  def visit(need,can,placed,support):
   self.bound['select']+=1
   if not need:
    yield tuple(sorted(placed));return
   row=min((self.rows[i]&can for i in indices(need)),key=int.bit_count)
   for j in indices(row):
    if j>=self.n:
     yield from visit(need^self.hit[j],can&~self.bad[j],placed,support);continue
    h=inverse(self.list[j]);p=self.ids[h]
    z=self.univ&~self.bad[p]
    for i in placed:z&=self.around(compose(h,self.list[i]))
    left=self.all^self.hit[p]
    if not self.fits(left,z):continue
    new={j:(left,z)}
    for i,(gap,avail)in support.items():
     a=avail&self.around(compose(inverse(self.list[i]),self.list[j]))
     if not self.fits(gap,a):break
     new[i]=gap,a
    else:yield from visit(need^self.hit[j],can&~self.bad[j],placed+(j,),new)
  return visit(self.all,self.univ,(),{})
 def _support(self,g):
  if g==I:return self.allowed
  if g in self.ids:return self.withmap.get(g,0)
  if self.clash(g):return 0
  h=inverse(g);L=self.allowed
  for b in self.used:
   if self.clash(compose(h,b)):L&=~self.withmap[b]
  return L
 def menu(self,u,W,slots):
  h=inverse(u)
  for v in W:
   slots&=self.support(compose(h,v))
   if not slots:break
  return slots
 def neighbors(self,g,j):return [compose(g,self.list[i])for i in self.S[j]]
 def third(self):
  L={}
  for i in range(len(self.S)):
   U=self.neighbors(I,i);W=[I]+U
   M={g:self.menu(g,W,self.allowed)for g in U}
   if all(M.values()):L[i]=M
  return L
 def join(self,i,domains,test):
  # No consistency constraint is imposed separately on ignored flat
  # bodies. All declared true-corner anchors remain in this one frame.
  core=self.neighbors(I,i)
  def dfs(M,W,T):
   self.bound['join']+=1
   if not M:return True
   u=min(M,key=lambda g:(M[g].bit_count(),g))
   for j in indices(M[u]):
    add=[g for g in self.neighbors(u,j)if g not in W]
    rest={}
    for v,candidates in M.items():
     if v==u:continue
     z=self.menu(v,add,candidates)
     if not z:break
     rest[v]=z
    else:
     if test and add and not self.sector(W+add,T+add):continue
     if dfs(rest,W+add,T+add):return True
   return False
  return dfs(domains,[I]+core,[])
 def sector(self,W,T):
  # At vC the 120-degree gap cannot receive a flat. One 60-degree
  # sector at that vertex must be occupied by an actual anchor.
  j=min(indices(self.all&(63<<12)))
  A=list(indices(self.rows[j]))
  assert A and max(A)<self.n
  domains=[]
  for u in T:
   choices=[compose(u,self.list[i])for i in A]
   if any(g in W for g in choices):continue
   live=[g for g in choices if all(not self.clash(compose(inverse(v),g))for v in W)]
   if not live:return False
   domains.append(live)
  def select(L):
   if not L:return True
   self.bound['C']+=1
   p=min(range(len(L)),key=lambda i:len(L[i]))
   for g in L[p]:
    h=inverse(g);rest=[]
    for j,V in enumerate(L):
     if j==p or g in V:continue
     opts=[v for v in V if not self.clash(compose(h,v))]
     if not opts:break
     rest.append(opts)
    else:
     if select(rest):return True
   return False
  return select(domains)
 def run(self):
  L=self.third()
  H=[i for i in L if self.join(i,L[i],False)]
  K=mask(H)
  Z=[i for i in H if all(z&K for z in L[i].values())]
  J=[i for i in H if self.join(i,L[i],True)]
  return [self.n,len(self.token),len(self.used),len(self.S),self.n_tokens,len(L),H,Z,J]
 def clear(self):
  self.around.cache_clear();self.support.cache_clear();self.fits.cache_clear();self.clash.cache_clear()
