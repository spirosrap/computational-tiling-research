"""Second witness check. Reads only the original public coordinate line
and the six-integer maps. No local geometry-module imports, no halo code."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import json
if not __debug__:raise RuntimeError('Use Python with assertions')
def triangles(text):
 z=list(map(int,text.split()))
 assert len(z)%2==0
 out=[]
 for i in range(0,len(z),2):
  a,k=divmod(z[i],3);b,h=divmod(z[i+1],3)
  assert k==h and k<2
  out.append(((2*a+2*k,2*b+2*k),(2*a+2,2*b),(2*a,2*b+2)))
 return out
def norm(p):
 x,y=p;return x*x+x*y+y*y
def vectors(g):
 a,b,c,d,x,y=g
 assert all(type(i)is int for i in g)
 assert norm((a,c))==norm((b,d))==norm((a-b,c-d))==1
 return lambda p:(a*p[0]+b*p[1]+x,c*p[0]+d*p[1]+y)
def axes(tri):
 X,Y=zip(*tri)
 return tuple((min(z),max(z))for z in (X,Y,[i+j for i,j in tri]))
def test(T,G,strict):
 assert len(G)==3 and G[0]==[[1,0,0,1,0,0]]
 shapes=[];layers=[];pairs=[];edges=Counter();samples=set()
 stats=[]
 for j,L in enumerate(G):
  assert L
  old=samples.copy()
  for g in L:
   u=vectors(g)
   parts=[tuple(map(u,a))for a in T]
   pos=list(map(axes,parts))
   neighbors=[]
   for n,prev in enumerate(shapes):
    touch=False
    for p in prev:
     for q in pos:
      sep=max(max(x-b,a-y)for (x,y),(a,b)in zip(p,q))
      assert sep>=0
      if not sep:touch=True
    if touch:
     neighbors.append(layers[n]);pairs.append((n,len(shapes)))
   if j:assert min(neighbors)==j-1
   layers.append(j);shapes.append(pos)
   for triangle in parts:
    for a,b in combinations(triangle,2):
     p,q=a;x,y=b;assert norm((p-x,q-y))==4
     m=((p+x)//2,(q+y)//2)
     for v in (a,b):
      e=tuple(sorted((m,v)));edges[e]+=1
      assert edges[e]<=2
      samples.update(e)
  graph=defaultdict(set)
  for (a,b),k in edges.items():
   if k==1:graph[a].add(b);graph[b].add(a)
  assert graph and old.isdisjoint(graph)
  groups=set(graph);n=0
  while groups:
   v=groups.pop();path=[v];n+=1
   for u in path:
    take=groups&graph[u];path.extend(take);groups-=take
  # An edge cycle is simple if every vertex has degree two and
  # there is one component. The mesh has no crossing edges.
  rank=sum(map(len,graph.values()))//2-len(graph)+n
  if strict or j<2:assert n==1 and all(len(g)==2 for g in graph.values())
  else:assert rank>=2
  stats.append((len(L),len(graph),rank))
 assert all(abs(layers[i]-layers[j])<=1 for i,j in pairs)
 return stats
def run(z):
 T=triangles(z['source'][0]);assert len(T)==int(z['id'].split('-')[0])
 A=test(T,z['strict_doubled'],True)
 B=test(T,[[g[:4]+[k*2 for k in g[4:]]for g in L]for L in z['registered']],False)
 return A,B
if __name__=='__main__':
 D=Path(__file__).resolve().parents[1]/'results'
 for p in sorted(D.glob('??-*.json')):
  if p.name.endswith('.proof.json'):continue
  print(p.stem,*run(json.loads(p.read_text())),flush=True)
 print('PASS projection intervals and exposed edges')
