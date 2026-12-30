"""Offline verifier of the 31-copy outer chain, both forbidden pairs
and the finite stars. All intervals are certified by whole cones."""
from projection import *
import disk as d
from copy import deepcopy
from math import gcd
def read(name):return json.loads((folder/name).read_text())
def cells(c):
 t.simple(c);W=t.polygon(c);x,y=zip(*W);P=set()
 for a,b,k in product(range(min(x),max(x)),range(min(y),max(y)),(0,1)):
  u=3*a+k+1;v=3*b+k+1
  vote=0
  for (i,j),(h,z)in zip(W,W[1:]):
   if (3*j<v)!=(3*z<v) and ((3*i-u)*(z-j)+(v-3*j)*(h-i)>0)==(z>j):vote^=1
  if vote:P.add((a,b,k))
 assert len(P)==t.area(W)
 d.disk(P);return frozenset(P)
def voids(P):
 x,y,_=zip(*P)
 Z=set(product(range(min(x)-1,max(x)+2),range(min(y)-1,max(y)+2),(0,1)))-P
 outside=min(Z);counts=[]
 while Z:
  V=[Z.pop()]
  for k in V:
   more=d.edge(k)&Z;Z-=more;V.extend(more)
  if outside not in V:counts.append(len(V))
 return sorted(counts)
def expand(g,a,b):
 assert t.integer(g,8)
 A,B,C,D,x,y,u,v=g
 return [A,B,C,D,a*x+b*u,a*y+b*v]
def signs_all(L):
 assert list(map(len,L))==[1,4,10,16]
 vertices=[]
 for g in sum(L,[]):
  assert t.integer(g,8)and tuple(g[:4])in M
  vertices.extend(axes(plus(act(g,p),g[4:]))for p in symbolic([X(1,0),X(0,1)]))
 for p,q in combinations(vertices,2):
  for i in range(3):
   x=p[i]-q[i];y=p[i+3]-q[i+3]
   assert x*y>=0 or x+y==0
def check_chain(L):
 signs_all(L)
 for a,b in ((1,1),(1,2),(2,1)):
  P=cells(X(a,b));n=len(P)
  assert n==7*a*a+18*a*b+12*b*b
  V=[[expand(g,a,b)for g in S]for S in L]
  assert d.check_layers(P,V,3,outer=True)==[1,4,10,16]
  S=set().union(*(d.image(tuple(g),P)for g in sum(V,[])))
  assert voids(S)==[a*(a+2*b)]*3
  for g,size in [((0,-1,-1,0,-a-b,a+2*b),a*(a+2*b)),((-1,0,0,-1,-a-b,b),2*a*b)]:
   Q=d.image(g,P)
   assert not P&Q and voids(P|Q)==[size]and 0<size<n
 d.image.cache_clear()
def chambers():
 return [('equal',(X(1,1),X(1,1))),('a<b',(X(1,1),X(0,1))),('a>b',(X(1,0),X(1,1)))]
def compact(S):
 # Deterministic maps and complete row projections. Stars contain only
 # whole columns. The remaining rows determine all omitted triples.
 return dict(maps=S.list,star=S.S,used=[str(h)for h in S.hit],tokens=S.token,need=str(S.all),result=S.run())
def verify(R):
 H=[1,71,78,80,123,153,156,232]
 assert list(R)==[label for label,_ in chambers()]
 for lab,c in chambers():
  for bans,k in enumerate((276,274,275,273)):
   S=Stars(c,bans)
   Q=compact(S)
   assert Q['result']==[k,17,40,337,63,35,H,[],[]if bans==3 else H]
   D=R[lab][bans]
   assert json.loads(json.dumps(Q))==D
   S.clear()
  print('PASS',lab,'337 first states with two-depth support, 8 joint roots, 0 fourth, 0 strict third')
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,TypeError,KeyError,IndexError):return
 raise ValueError('Accepted invalid control '+name)
def controls(L,R):
 count=0
 for i,S in enumerate(L):
  for j in range(len(S)):
   bad=deepcopy(L);del bad[i][j]
   reject('missing pose',lambda:check_chain(bad));count+=1
 for k in range(8):
  bad=deepcopy(L);bad[1][0][k]+=1
  reject('wrong coefficient',lambda:check_chain(bad));count+=1
 bad=deepcopy(L);bad[2][1]=bad[2][2]
 reject('duplicate',lambda:check_chain(bad));count+=1
 P=cells(X(1,1));U=[[expand(g,1,1)for g in S]for S in L]
 reject('outer as strict',lambda:d.check_layers(P,U,3));count+=1
 for field in ['maps','star','used','tokens','result']:
  bad=deepcopy(R);bad['equal'][0][field].pop()
  reject('incomplete projection',lambda:verify(bad));count+=1
 reject('crossed chamber',lambda:Body((X(1,0),X(0,1))));count+=1
 assert count==47
 print('PASS',count,'rejection controls and two single-pocket relaxations per range')
if __name__=='__main__':
 L=read('chain.json')
 check_chain(L);print('PASS real family, single-fraction tie, 31 copies, 3 final holes and both smaller pockets')
 U=read('records.json')
 verify(U);controls(L,U)
 print('PASS Pockets11')
