"""Second derivation by complete cyclic junction words at the far end,
then enumerating all possible previous endpoints of the designated seam.
No gap-recursion, forward ray generation or corner deduplication is assumed."""
from collections import defaultdict,Counter
from itertools import product,combinations
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
def make_wedges():
 sizes=[2,2,4,2,2,1,4,4,2,2,2,4,2]
 W=defaultdict(list)
 for i,n in enumerate(sizes):
  x=4*i;y=(4*i-3)%52
  W[n].extend([(x,y),(y,x)])
  W[3].extend([(x+2,x+3),(x+3,x+2)])
 return W
W=make_wedges()
angle={x:h for h,V in W.items()for x,y in V}
assert len(angle)==52
def circles():
 for i in range(1,32):
  cuts=[0]+[1+u for u in range(5)if i>>u&1]+[6]
  sizes=[y-x for x,y in zip(cuts,cuts[1:])]
  if sizes==[3,3]:continue
  yield from product(*(W[t]for t in sizes))
def ray(d,x,s,y):
 # Keep both orders for equal promised depths.
 return (s,y,d,x)if s>d else(d,x,s,y)
def earlier(a,b):
 for start,second in ((False,False),(True,False),(False,True)):
  i=a//4;j=b//4
  x=4*i+2*start+1-a%2;y=4*j+2*second+1-b%2
  if angle[x]+angle[y]>6:continue
  partial1=start or a%4>=2
  partial2=second or b%4>=2
  if partial1 and partial2:s=None
  elif partial1:s=1
  elif partial2:s=-1
  else:s=0
  if s and i==j:continue
  yield x,y,s
def records():
 V=defaultdict(list);first=defaultdict(list)
 for a in angle:
  for b in angle:
   if a%4>=2 and b%4>=2 or angle[a]+angle[b]>6:continue
   for x,y,s in earlier(a,b):
    V[0,x,0,y].append((s,bool(a&2 or b&2),(),None))
 count=0
 for C in circles():
  count+=1
  assert sum(angle[x]for x,y in C)==6
  n=len(C);a=C[0][0];b=C[-1][1]
  flat=[j for j,(x,y)in enumerate(C)if x%4>=2]
  if flat:
   j,=flat
   f=C[j][0]//4
   eq=(f,*sorted((C[j-1][1]//4,C[(j+1)%n][0]//4)))
   incident=((j-1)%n,j)
  # Record all seam requirements in cyclic order. Omit only
  # the last-to-first seam when it is the incoming arc.
  for depth in range(1,4):
   for last in (depth-1,depth):
    scores=[depth]+[depth-1]*(n-2)+[last]
    edges=tuple(ray(scores[i],C[i][1],scores[(i+1)%n],C[(i+1)%n][0])for i in range(n))
    if depth==3 and last==2 and a%4==1:
     # First wedge is the root. Its first ray is the backward ray.
     corner=(a//4+1)%13
     z=(eq,tuple(edges[i]for i in incident))if flat else None
     first[3,4*corner,3,99].append((None,False,edges,z))
    for x,y,s in earlier(a,b):
     z=None
     if flat and not (n-1 in incident and (x%4>=2 or y%4>=2)):
      z=(eq,tuple(edges[i]for i in incident if i<n-1))
     V[depth,x,last,y].append((s,bool(a&2 or b&2),edges[:-1],z))
 assert count==17760 and len(first)==13
 V.update(first)
 return dict(V)
def simplify(V):
 # Whole rounds in which an entire alternative is required.
 while True:
  W={}
  for p,A in V.items():
   Y=[r for r in A if all(e in V for e in r[2])]
   if Y:W[p]=Y
  if len(W)==len(V):return W
  V=W
def encode(M,filename):
 P=sorted(M)
 idx={u:i for i,u in enumerate(P)}
 with open(filename,'w')as f:
  print(len(P),*(idx[3,4*i,3,99]for i in range(13)),file=f)
  for k,u,h,v in P:
   V=M[k,u,h,v]
   print(u//4,v//4,len(V),file=f)
   for s,m,R,z in V:
    print(2 if s is None else s,int(m),len(R),*(idx[r]for r in R),file=f)
  H=M[3,20,3,99]
  print(len(H),file=f)
  for _,_,R,z in H:
   q,check=z if z else ([],())
   name=''.join(chr(65+i)for i in q)or 'free'
   print(name,len(R),*(idx[r]for r in R),len(check),*(idx[r]for r in check),file=f)
def compare(V):
 # Compare full clauses, including conditional sum data, after forgetting
 # the order in pairs of equally deep owners. Duplicate alternatives do not matter.
 import ports
 def F(p):return p if p[3]==99 else ports.pair(*p)
 def actions(A,reverse=False):
  def clean(X):return tuple(sorted(map(F,X)))
  return {(-d if reverse and d is not None else d,m,clean(T),(z[0],clean(z[1]))if z else None)for d,m,T,z in A}
 G=ports.rules(3)
 assert {F(p)for p in V}==set(G)
 for p,T in V.items():assert actions(T,p!=F(p))==actions(G[F(p)]),p
 print('PASS both orders, all 17,760 junction words, full continuation and sum data')
def produce(tmp):
 M=simplify(records())
 compare(M);encode(M,tmp/'words')
 print('PASS secondary rules',len(M),sum(map(len,M.values())))
if __name__=='__main__':produce(Path(sys.argv[1]))
