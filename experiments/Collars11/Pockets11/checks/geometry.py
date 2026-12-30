"""Affine isometries and certified open-interval conflicts in a single frame.
An ordered pair of vectors gives the values on two generating rays."""
from collections import defaultdict,Counter
from functools import cache,lru_cache
from fractions import Fraction as Q
from itertools import combinations,product
from pathlib import Path
import sys,json
import tiles as t
from disk import M,I as I6
if not __debug__:raise RuntimeError('Assertions required')
folder=Path(__file__).resolve().parent.parent/'results'
V=t.U
origin=(0,)*4
I=I6+(0,0)
def X(a,b):
 s=a+b
 return a,b,s,s,s,b,s,s,s,s,s
def Y(a,d):
 s=a+d
 return a,a,s,d,a,a,s,d,a,a,a
def plus(p,q):
 a,b,c,d=p;x,y,z,w=q;return a+x,b+y,c+z,d+w
def minus(p):
 a,b,c,d=p;return -a,-b,-c,-d
def point(p):
 a,b,c,d=p;return a+c,b+d
def axes(p):
 a,b,c,d=p;return a,b,a+b,c,d,c+d
def act(m,p):
 a,b,c,d=m[:4];x,y,z,w=p
 return a*x+b*y,c*x+d*y,a*z+b*w,c*z+d*w
@cache
def times(m,n):
 a,b,c,d=m;v,w,x,y=n
 return a*v+b*x,a*w+b*y,c*v+d*x,c*w+d*y
def compose(g,h):return times(g[:4],h[:4])+plus(g[4:],act(g,h[4:]))
@lru_cache(maxsize=160000)
def inverse(g):
 a,b,c,d=g[:4];u=a*d-b*c
 h=(u*d,-u*b,-u*c,u*a)
 return h+minus(act(h,g[4:]))
def value(g):return g[:4]+point(g[4:])
def cyc(h):return h%6
@cache
def wedge(m,i):
 x,y=t.D[i],(t.D[i-1]+3)%6
 n=(y-x)%6
 if m[0]*m[3]<m[1]*m[2]:x=y
 k=V.index(t.act(m,V[x]))
 return sum(1<<((k+j)%6)for j in range(n))
def contact(C,m,p):
 for i,b in enumerate(C):
  if b==p:return wedge(m,i)
 for i,b in enumerate(C):
  y=C[(i+1)%11];r=t.dif(y,b);s=t.dif(p,b)
  if t.det(r,s):continue
  if all(min(u,v)<=h<=max(u,v)for u,v,h in zip(b,y,p)):
   a=V.index(t.act(m,V[t.D[i]]))
   if m[0]*m[3]<m[1]*m[2]:a=(a+3)%6
   return sum(1<<((a+j)%6)for j in range(3))
 return 0
def mask(R):
 h=0
 for p in R:h|=1<<p
 return h
def indices(n):
 while n:
  b=n&-n;n-=b;yield b.bit_length()-1
def vertical(R):
 # Each vertical strip between consecutive vertex x values. Match the
 # lower and upper intersections by parity and retain affine forms.
 T=list(zip(*[t.polygon(c)[:-1]for c in R]))
 W=[p+q for p,q in T]
 P=list(map(point,W))
 heights={x:(a,c)for (x,y),(a,b,c,d)in zip(P,W)}
 assert len(heights)==len(set((a,c)for a,b,c,d in W))
 H=sorted(heights)
 out=[]
 for i,j in zip(H,H[1:]):
  L=[];p,u=heights[i];q,v=heights[j]
  assert p<=q and u<=v
  for k in range(11):
   x,_=P[k];y,_=P[(k+1)%11]
   if min(x,y)>i or max(x,y)<j:continue
   a,b,c,d=W[k];dx,dy=V[t.D[k]]
   assert abs(dx)==1
   h=dx*dy
   A=p,b+h*(p-a),u,d+h*(u-c)
   B=q,b+h*(q-a),v,d+h*(v-c)
   L.append((point(A)[1]+point(B)[1],A,B))
  assert len(L)%2==0;L.sort()
  for (r,a,b),(s,c,d)in zip(L[::2],L[1::2],strict=True):
   assert r<s and all(h[k]<=j[k]for h,j in ((a,c),(b,d))for k in (1,3))
   out.append((a,b,d,c))
 return out
def extents(m,w):
 cols=list(zip(*(axes(act(m,x))for x in w)))
 return tuple((min(r),max(r))for r in cols)
def signs(C,D):
 # The sign of every native/anchored comparison must be constant
 # on the relative interior. Check both native differences and sums.
 V=t.polygon(C)[:-1];W=t.polygon(D)[:-1]
 cols=[axes(v+w)for v,w in zip(V,W)]
 all1={(p[i]-q[i],p[i+3]-q[i+3])for i in range(3)for p in cols for q in cols}
 return all((a-c)*(b-d)>=0 for a,b in all1 for c,d in all1)
def symbolic(R):return [(p+q)for p,q in zip(*(t.polygon(c)[:-1]for c in R))]
class Body:
 def __init__(self,R,bans=0):
  assert len(R)==2 and signs(*R)
  for c in R:assert len(c)==11 and min(c)>=0 and t.polygon(c)[-1]==(0,0)
  C=tuple(map(sum,zip(*R)));t.simple(C)
  self.R=R;self.V=symbolic(R);self.physical=list(map(point,self.V))
  self.vertices={m:[t.act(m,p)for p in self.physical]for m in M}
  parts=vertical(R)
  self.tables={m:[extents(m,w)for w in parts]for m in M}
  self.bans=set();self.hits=Counter()
  if bans:
   assert 1<=bans<=3 and all(c==X(*c[:2])for c in R)
   if bans&1:
    g=(0,-1,-1,0)+self.V[3];self.bans.update([g,inverse(g)])
   if bans&2:self.bans.add((-1,0,0,-1)+self.V[2])
  self.clash=lru_cache(maxsize=220000)(self._clash)
  self.ids={}
  self.list=[];self.hit=[];self.token=[]
  self.all=((1<<66)-1)^self.mark(I)
  for m in M:
   for p in self.V:
    for q in self.V:
     g=m+plus(p,minus(act(m,q)))
     if g in self.ids or g==I or self.clash(g):continue
     h=self.mark(g)
     assert h and not h&~self.all
     self.ids[g]=len(self.list);self.list.append(g);self.hit.append(h)
  assert len(set(map(value,self.list)))==len(self.list)
  for g in self.list:assert inverse(g)in self.ids
  self.n=len(self.list)
  for i,j in product(range(11),range(6)):
   h=sum(1<<(6*i+(j+k)%6)for k in range(3))
   if not h&~self.all:self.hit.append(h);self.token.append((i,j))
  self.rows=[mask(i for i,h in enumerate(self.hit)if (h>>j)&1)for j in range(66)]
 def mark(self,g):
  p=point(g[4:])
  return sum(contact(self.vertices[g[:4]],g[:4],t.dif(v,p))<<(6*i)for i,v in enumerate(self.physical))
 def _clash(self,g):
  if g in self.bans:return True
  m=g[:4];x,y,z,w=g[4:]
  if m==I[:4]and not ((x+z and x*z>=0)or(y+w and y*w>=0)):return False
  delta=axes(g[4:])
  # A single pair of strips suffices for all parameters. For each
  # supporting inequality require weakness at both ends and strictness
  # at one or both. Failure returns no conclusion.
  for A in self.tables[I[:4]]:
   for B in self.tables[m]:
    for i in range(3):
     a,b=A[i];c,d=B[i];u=delta[i]
     v=b-c-u;f=d+u-a
     if min(v,f)<0:break
     a,b=A[i+3];c,d=B[i+3];u=delta[i+3]
     r=b-c-u;s=d+u-a
     if min(r,s)<0 or v+r==0 or f+s==0:break
    else:return True
  return False
