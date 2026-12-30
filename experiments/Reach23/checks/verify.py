"""A separate vertex-based checker. Standard Python with assertions enabled. No search-module imports."""
import json
from itertools import product,combinations
from functools import lru_cache
from collections import Counter,defaultdict
from pathlib import Path
import sys
if not __debug__:raise RuntimeError("Enable assertions")
def read(p):return json.loads(Path(p).read_text())
VECT=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
def lin(m,v):
 x,y=v
 return m[0]*x+m[1]*y,m[2]*x+m[3]*y
M=[t for t in product((-1,0,1),repeat=4) if set(lin(t,v)for v in VECT)==set(VECT)]
assert len(M)==12
I=(1,0,0,1,0,0)
def intseq(x,n):return isinstance(x,(list,tuple)) and len(x)==n and all(type(a)is int for a in x)
def pose(g):
 assert intseq(g,6) and tuple(g[:4]) in M
 return tuple(g)
def point(g,v):
 x,y=lin(g,v);return x+g[4],y+g[5]
def compose(g,h):
 u,v=point(g,h[4:])
 x,y=lin(g,(h[0],h[2]));a,b=lin(g,(h[1],h[3]));return x,a,y,b,u,v
def inverse(g):
 a,b,c,d,x,y=g;s=a*d-b*c;m=(s*d,-s*b,-s*c,s*a)
 return m+lin(m,(-x,-y))
@lru_cache(None)
def vertices(t):
 x,y,s=t
 return frozenset(((x,y),(x+1,y),(x,y+1)) if s==0 else ((x+1,y+1),(x+1,y),(x,y+1)))
def code(V):
 i,j=map(min,zip(*V));t=i,j,int((i,j)not in V)
 assert vertices(t)==V
 return t
@lru_cache(maxsize=180000)
def tri(g,t):return code({point(g,v) for v in vertices(t)})
@lru_cache(maxsize=35000)
def image(g,T):return frozenset(tri(g,t) for t in T)
def body(data):
 assert data and all(intseq(t,3)and t[2] in (0,1)for t in data)
 T=frozenset(map(tuple,data))
 assert len(T)==len(data)
 return T
@lru_cache(None)
def meet(v):
 x,y=v
 return frozenset((a,b,c) for a in (x-1,x) for b in (y-1,y) for c in (0,1) if v in vertices((a,b,c)))
def points(T):return set().union(*(vertices(t)for t in T))
def halo(T):return set().union(*(meet(v)for v in points(T)))-T
@lru_cache(None)
def edge(t):
 return {u for v in vertices(t)for u in meet(v)if len(vertices(u)&vertices(t))==2}
def path_connected(T):
 Q=[min(T)];S=set(Q)
 for t in Q:
  for u in edge(t):
   if u in T and u not in S:Q.append(u);S.add(u)
 return S==T
def disk(T):
 assert path_connected(T)
 X,Y,_=zip(*T)
 U=set(product(range(min(X)-1,max(X)+2),range(min(Y)-1,max(Y)+2),range(2)))-T
 assert path_connected(U)
 for v in points(T):
  assert path_connected(T&meet(v))
def has_hole(T):
 X,Y,_=zip(*T)
 complement=set(product(range(min(X)-1,max(X)+2),range(min(Y)-1,max(Y)+2),range(2)))-T
 return not path_connected(complement)
def check_layers(P,G,d,outer=False):
 assert len(G)==d+1 and G[0]==[list(I)]
 occupied=set();maps={};levels=[]
 for i,L in enumerate(G):
  assert L
  for g in L:
   T=image(pose(g),P)
   assert not occupied&T
   occupied.update(T);maps[T]=i
  if outer and i==d:assert has_hole(occupied)
  else:disk(occupied)
  for T,j in maps.items():
   if j<i:assert halo(T)<=occupied
  levels.append(len(L))
 # Distances recomputed from *all* physical pair contacts.
 assert maps[P]==0
 H={T:points(T)for T in maps}
 for T,i in maps.items():
  if T!=P:assert min(j for U,j in maps.items()if U!=T and H[T]&H[U])==i-1
 return levels
def check_period(P,W):
 assert intseq(W['hnf'],3)
 w,b,h=W['hnf'];assert w>0 and h>0 and 0<=b<w
 T=set()
 for g in W['maps']:
  for x,y,k in image(pose(g),P):
   u,v=divmod(y,h);p=((x-b*u)%w,v,k)
   assert p not in T
   T.add(p)
 assert len(T)==len(P)*len(W['maps'])==2*w*h
def mask(xs):
 a=bytearray()
 for i in xs:
  b,r=divmod(i,8)
  if b>=len(a):a.extend(bytes(b+1-len(a)))
  a[b]|=1<<r
 return int.from_bytes(a,'little')
def inds(z):
 if z.bit_length()>30000:
  a=z.to_bytes((z.bit_length()+7)//8,'little')
  for j,x in enumerate(a):
   while x:
    b=x&-x;x-=b;yield 8*j+b.bit_length()-1
  return
 while z:
  b=z&-z;z-=b;yield b.bit_length()-1
class Proof:
 @lru_cache(None)
 def restrict(self,T):
  if T==self.P:return self.all
  if T&self.halo:
   if T not in self.idx:return 0
   return self.by[self.idx[T]]
  z=self.all
  for i,t in enumerate(self.Q):
   if t&T:z&=~self.by[i]
  return z
 def around(self,g,i):
  return {image(g,self.P):g}|{image(g,self.Q[q]):compose(g,self.F[q]) for q in self.S[i]}
 def menu(self,g,W,live):
  h=inverse(g)
  for t in W:
   live&=self.restrict(image(h,t))
   if not live:break
  return live
 def pack(self,W,centers,live):
  # Work in global placements and test body conflicts directly. At a
  # partial assignment, update every unassigned center by its visible bodies.
  def dfs(left,seen,labels):
   if not left:yield tuple(sorted(labels)),seen;return
   g=min(left,key=lambda x:(left[x].bit_count(),x))
   for j in inds(left[g]):
    B=self.around(g,j)
    if any(t!=u and t&u for t in B for u in seen):continue
    rest={}
    for h,z in left.items():
     if h==g:continue
     r=self.menu(h,B,z)
     if not r:break
     rest[h]=r
    else:yield from dfs(rest,seen|B,labels+[(g,j)])
  menus={g:self.menu(g,W,live) for g in centers}
  if all(menus.values()):yield from dfs(menus,W,[])
