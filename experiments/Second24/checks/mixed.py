"""Verify strict failure when some first neighbors move. Maintain only
accepted placements in two forced translation classes. Others are free."""
from data import *
from double import *
from types import SimpleNamespace
from functools import cache
DIRECTION={(0,1):(0,1),(1,0):(1,0),(1,1):(-1,1)}
def mod(p):return p[0]%2,p[1]%2
def cross(u,v):return u[0]*v[1]-u[1]*v[0]
def sub(p,q):return p[0]-q[0],p[1]-q[1]
def derivative(R,U,e):
 # Count oriented sides of this complementary component independently
 # of how the discovery code traversed the triangle mesh.
 a=0
 for t in R:
  for y in edge(t)&U:
   p,q=vertices(t)&vertices(y)
   z,=vertices(t)-vertices(y)
   d=sub(q,p)
   a+=cross(e,d)*(1 if cross(d,sub(z,p))>0 else -1)
 return a
def area(X,U,e,n,record,quarters):
 local=[(min(R),len(R),derivative(R,U,e))for R in cavities(X)]
 if quarters:
  fixed,moved=scale(X-U),scale(U)
  for sign in (-1,1):
   A=image(I[:4]+(sign*e[0],sign*e[1]),moved)
   assert A.isdisjoint(fixed)
   assert sorted(len(v)for v in cavities(A|fixed))==sorted(4*(j+sign*h)for _,j,h in local)
 p,j,h=record
 assert intseq(p,3)and intseq([j,h],2)and (tuple(p),j,h)in local
 if not h:assert j%(4*n)
 else:
  # Exact endpoints are open.
  low=j-2*abs(h);high=j+2*abs(h)
  assert all(not low<4*i*n<high for i in range(1,high//(4*n)+1))
 return abs(h)
def sectors(p):
 x,y=p
 V=[(x+a,y+b)for a,b in VECT]
 return [code({p,V[j],V[(j+1)%6]})for j in range(6)]
def check_mixed(A,i,tree,quarters=True):
 assert i in A.odd
 P=A.P;prep=fresh(P);n=len(P)//4
 G=[I]+[A.F[j]for j in A.S[i]]
 core=[g for g in G if even(g)]
 J=[g for g in G if not even(g)]
 c=midpoint_links(P,core,J)
 assert len(set(c.values()))==1
 t=mod(J[0][-2:]);e=DIRECTION[t]
 assert all(mod(g[-2:])==t for g in J)
 X=frozenset().union(*(image(g,P) for g in G))
 S=frozenset().union(*(image(g,P) for g in J))
 stats=Counter({'roots':1,'shifted first neighbors':len(J),'nodes':1})
 if tree=='old':
  assert has_hole(X)
  stats['first holes']+=1
  return stats
 assert not has_hole(X)
 stats['nodes']=0
 old=points(X)
 @cache
 def corners(p):
  # This enumerator aligns true corners, not faces. The even
  # points in the doubled source are the original mesh vertices.
  opts=set()
  for m,Y in prep:
   for u in points(Y):
    if mod(u)!=(0,0)or len(meet(u)&Y)in (3,6):continue
    g=m+sub(p,u);T=image(g,P)
    if X.isdisjoint(T):opts.add(T)
  return opts
 def walk(Y,U,clause):
  stats['nodes']+=1
  if clause[0]=='area':
   assert len(clause)==2
   z=area(Y,U,e,n,clause[1],quarters)
   stats['area']+=1
   if z:stats['changing']+=1
   return
  if clause[0]=='cover':
   a,b,h,k=clause[1]
   assert a in (0,1)
   R=X-S if a else S
   H=halo(R)-Y
   T=Covers(P,H,Y,prep)
   assert next(T.enum(),None)is None
   assert (b,h,k)==(len(H),len(T.T),T.total)
   stats['covers']+=1;stats['cover nodes']+=T.total
   return
  raw,j,m,branches=clause
  assert intseq(raw,2)and intseq([j,m],2)and 0<=j<6 and m in (1,2,4,5)
  p=tuple(raw)
  assert p in old and mod(p)in ((0,0),t)
  V=sectors(p)
  assert V[j-1]in Y and V[(j+m)%6]in Y and all(V[(j+k)%6]not in Y for k in range(m))
  hits={V[j]}if m<3 else {V[j],V[(j+m-1)%6]}
  possible={T for T in corners(p)if T&hits and not T&Y}
  stats['rows']+=1
  if not possible:stats['empty']+=1
  for g,child in branches:
   g=pose(g);T=image(g,P)
   assert mod(g[-2:])==mod(p)and T in possible
   possible.remove(T)
   walk(Y|T,U if even(g)else U|T,child)
  assert not possible
 walk(X,S,tree)
 corners.cache_clear()
 return stats
def family(data,records,quarters=True):
 assert set(records)=={r['tag']for r in data if r['odd']}
 total=Counter()
 for r in data:
  if not r['odd']:continue
  tag=r['tag'];trees=records[tag]
  assert [i for i,_ in trees]==r['odd']
  A=SimpleNamespace(F=[pose(g)for g in r['g']],P=scale(unpack(r['row'])[1]),S=r['stars'],odd=r['odd'])
  stats=Counter()
  for i,z in trees:stats+=check_mixed(A,i,z,quarters)
  print(tag,stats['roots'],stats['nodes'],stats['area'],stats['covers'],flush=True)
  total+=stats;purge()
 return total
if __name__=='__main__':
 data=json.load(gzip.open(OUT/'resolved.gz'))
 print('PASS mixed first rings',family(data,read(OUT/'mixed.json')))
