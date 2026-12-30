"""Integer linear gluing certificates. Independent of elimination or period search."""
from collections import Counter,defaultdict
from functools import cache
from fractions import Fraction
from itertools import combinations,product
from math import gcd,lcm
from pathlib import Path
import json,sys
if not __debug__:raise RuntimeError("Enable assertions")
D=(5,0,5,0,1,3,2,1,2,3,4,3,4)
U=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
L=(1,1,1,2,1,1,1,1,1,1,1,1,1)
def add(p,q):return p[0]+q[0],p[1]+q[1]
def smul(a,p):return a*p[0],a*p[1]
def dif(p,q):return p[0]-q[0],p[1]-q[1]
def det(p,q):return p[0]*q[1]-p[1]*q[0]
def dot(f,x):return sum(a*b for a,b in zip(f,x,strict=True))
def act(M,p):
 a,b,c,d=M
 return a*p[0]+b*p[1],c*p[0]+d*p[1]
def integer(A,n):return isinstance(A,(list,tuple))and len(A)==n and all(type(x)is int for x in A)
def primitive(c):
 m=gcd(*c);assert m>0
 return tuple(x//m for x in c)
def polygon(c):
 v=(0,0);V=[]
 for k,d in zip(c,D,strict=True):
  V.append(v);v=add(v,smul(k,U[d]))
 return V+[v]
def area(P):return sum(det(a,b)for a,b in zip(P,P[1:]))
def simple(c):
 V=polygon(c);assert min(c)>0 and V[-1]==V[0] and area(V)>0
 def opp(a,b,p,q):
  return det(dif(b,a),dif(p,a))*det(dif(b,a),dif(q,a))<=0
 for i,j in combinations(range(13),2):
  if j-i in (1,12):continue
  a,b,p,q=V[i],V[i+1],V[j],V[j+1]
  if any(max(x,y)<min(z,w)or max(z,w)<min(x,y)for x,y,z,w in zip(a,b,p,q)):continue
  assert not(opp(a,b,p,q)and opp(p,q,a,b))
 return True

def layer_graph(T):
 R,C=T['r'],T['n'];n=len(R)
 assert n>=1 and R[0]==[1,0,0,1]and integer(C,13*n) and min(C)>=0
 order={};angles={};rings=[]
 for j,M in enumerate(R):
  assert integer(M,4)and set(act(M,r)for r in U)==set(U)
  sign=M[0]*M[3]-M[1]*M[2]
  cycle=[]
  for i in (range(13)if sign>0 else reversed(range(13))):
   e=13*j+i;v=(i+(sign<0))%13
   for k in range(C[e]+1):
    angles[e,k]=3 if k else (D[v-1]+3-D[v])%6
    cycle.append((e,k))
  for a,b in zip(cycle,cycle[1:]+cycle[:1]):order[a]=b
  rings.append(cycle)
 opp={}
 for rec in T['p']:
  assert integer(rec,6)
  i,j,k,l,x,y=rec
  assert (i,j)!=(k,l) and (i,j)not in opp and (k,l)not in opp
  opp[i,j]=k,l,x,y;opp[k,l]=i,j,-x,-y
 assert set(opp)==set(order)
 def across(v):
  i,j,x,y=v;k,l,a,b=opp[i,j]
  return k,l,x+a,y+b
 def owner(v):
  i,j,x,y=v;return i//13,x,y
 @cache
 def star(v):
  a=v;cycle=[];seen=set();total=0
  while True:
   p=owner(a);assert p not in seen and len(cycle)<6
   seen.add(p);cycle.append(a);total+=angles[a[:2]]
   i,j,x,y=across(a);a=(*order[i,j],x,y)
   if a==v:break
  assert total==6
  return tuple(cycle)
 def vertices(t):
  j,x,y=t
  for e,k in rings[j]:yield e,k,x,y
 adj=[];counts=Counter()
 for i in range(n):
  t=(i,0,0);S=set()
  for v in vertices(t):
   A=star(v);counts[len(A)]+=1;S.update(owner(a)for a in A)
  S.remove(t);adj.append(S)
 for j,A in enumerate(adj):
  for u,x,y in A:assert (j,-x,-y)in adj[u]
 def balls(base):
  W=set();B={(base,0,0)};result=[]
  for r in range(7):
   assert B and W.isdisjoint(B);W|=B;result.append(sorted(B))
   V=set();E=set()
   for t in W:
    for v in vertices(t):
     E.add(min(v,across(v)));V.add(min(star(v)))
   if len(V)-len(E)+len(W)!=1:return
   for v in V:
    Z=[owner(a)in W for a in star(v)]
    if sum(x and not y for x,y in zip(Z,Z[1:]+Z[:1]))>1:return
   B={(k,x+a,y+b)for j,x,y in B for k,a,b in adj[j]}-W
  return result
 for i in range(n):
  Z=balls(i)
  if Z:return i,Z,counts,[len(a)for a in adj]
 raise ValueError("No strict disk through layer six at any representative")

def values(T,c):
 # Evaluate *all* endpoint constraints including closure at any vector c,
 # with no a priori assumption that an edge length or atom is positive.
 R,C,X=T['r'],T['n'],T['x']
 assert integer(c,13)
 y=iter(dot(f,c)for f in X)
 b=(next(y),next(y));d=(next(y),next(y))
 tr=[(next(y),next(y))for _ in R]
 V=polygon(c);gaps=[];eq=[*V[-1],*tr[0]];atoms={}
 for j,M in enumerate(R):
  sign=M[0]*M[3]-M[1]*M[2]
  W=[add(tr[j],act(M,v))for v in V]
  for k in range(13):
   e=j*13+k;s=0;p=W[k+(sign<0)];r=smul(sign,act(M,U[D[k]]))
   assert add(p,smul(c[k],r))==W[k+(sign>0)]
   for i in range(C[e]+1):
    t=next(y)if i<C[e]else c[k]
    atoms[e,i]=add(p,smul(s,r)),add(p,smul(t,r))
    gaps.append(t-s);s=t
 assert next(y,None)is None
 for i,j,k,l,x,z in T['p']:
  a,e=atoms.pop((i,j));h,q=atoms.pop((k,l));v=add(smul(x,b),smul(z,d))
  eq.extend(dif(a,add(v,q)));eq.extend(dif(e,add(v,h)))
 assert not atoms
 return tuple(eq),tuple(gaps),2*det(b,d)-len(R)*area(V)

def row_basis(A):
 # Integer representatives of canonical reduced row echelon forms.
 R=[list(map(Fraction,r))for r in A if any(r)]
 p=0;idx=[]
 for j in range(13):
  k=next((i for i in range(p,len(R))if R[i][j]),None)
  if k is None:continue
  R[k],R[p]=R[p],R[k];a=R[p][j];R[p]=[v/a for v in R[p]]
  for i in range(len(R)):
   if i==p or not R[i][j]:continue
   a=R[i][j];R[i]=[x-a*y for x,y in zip(R[i],R[p])]
  idx.append(j);p+=1
 assert not any(any(r)for r in R[p:])
 def prim(r):
  m=lcm(*(x.denominator for x in r));return primitive([int(x*m)for x in r])
 kern=[]
 for j in range(13):
  if j in idx:continue
  v=[Fraction(int(h==j))for h in range(13)]
  for i,k in enumerate(idx):v[k]=-R[i][j]
  kern.append(prim(v))
 return tuple(prim(r)for r in R[:p]),kern
def check(T):
 assert set(T)=={'r','n','p','x'}
 assert all(integer(f,13)for f in T['x'])
 assert len(T['x'])==4+2*len(T['r'])+sum(T['n'])
 base,B,counts,deg=layer_graph(T)
 Z=[values(T,tuple(int(i==j)for i in range(13)))for j in range(13)]
 E,K=row_basis(tuple(zip(*(v[0]for v in Z),strict=True)))
 G=tuple(sorted({primitive(g)for g in zip(*(v[1]for v in Z),strict=True)}))
 assert K
 for c in K+[tuple(x+y for x,y in zip(a,b))for a,b in combinations(K,2)]:
  eq,_,err=values(T,c)
  assert not any(eq)and err==0
 return E,G,[base,B,dict(counts),deg]
