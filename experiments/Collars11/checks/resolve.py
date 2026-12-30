"""Complete depth-three proof from all equality partitions to small geometry.
The archived case splits are untrusted hints. Every branch must be justified.
"""
from algebra import *
from models import models,contained,reject,controls
from supports import group
from itertools import permutations
import gzip
def batches(A):
 for i in range(0,len(A),2048):
  yield from group(A[i:i+2048])
def initial(path,S):
 A=[];words=path.read_text().splitlines()
 assert len(words)==len(set(words))==69095
 for p in words:
  R=starting(p,'free')
  if usable(p,R):A.append((p,R))
 print('PASS',len(A),'positive candidate partitions')
 assert len(A)==40392
 free=[];total=dead=periodic=0
 for p,R,opts in batches(A):
  for q in opts:
   total+=1
   Y=R if q=='free'else clip(R,form(q))
   if not usable(p,Y):dead+=1;continue
   if any(contained(Y,E)for j,E in S.items()if j<100):periodic+=1;continue
   free.append((p,q))
 print('PASS',total,'choices for A',dead,'infeasible',periodic,'covered',len(free),'pending')
 assert (total,dead,periodic,len(free))==(28643,6569,20827,1247)
 out={};n=0
 for p,q in free:
  for perm in permutations(sorted(set(p))):
   o=''.join(perm)
   R=tuple(sorted(wedges(p,o,q)))
   if R:
    assert usable(p,R)
    n+=1
    out[p,R]=(p,q,o,())
 print('PASS order chambers',n,'distinct',len(out))
 assert n==39093 and len(out)==37413
 tasks={R:out[p,R]for p,R,args in batches(list(out))}
 assert len(tasks)==2476
 print('PASS initial support',len(tasks))
 return tasks
def loadcuts():
 D={}
 with gzip.open(base/'cuts.jsonl.gz','rt')as f:
  for line in f:
   R,v=json.loads(line);R=tuple(map(tuple,R))
   assert len(R)and R not in D
   assert all(t.integer(y,11)and min(y)>=0 and y==t.primitive(y)for y in R)
   D[R]=v
 assert len(D)==6095
 return D
def expand(R,state,h,Z):
 p,q,o,extra=state
 k=key(tuple(ord(c)-65 for c in h),R)
 assert k
 u=extra+(h,)
 C=tuple(sorted(wedges(p,o,q,tuple(form(v)for v in u))))
 assert tuple(map(tuple,Z))==C and C and rank(C)+1==rank(R)
 return k,C,(p,q,o,u)
def exhaust(todo,denied):
 for i in range(0,len(todo),1800):
  group(todo[i:i+1800],denied[i:i+1800])
def seed(R):
 assert R==(t.L,)
def cross(R,v):
 z=failure(R)
 assert z is not None and list(z)==v[1:]
def check(D,starts,S):
 todo=[];denied=[];seen=set();openings=set();numbers=Counter()
 queue=dict(starts);regressions=[]
 while queue:
  R,state=queue.popitem()
  if R in seen:continue
  seen.add(R);p,q,o,extra=state
  assert usable(p,R)and tuple(sorted(wedges(p,o,q,tuple(form(s)for s in extra))))==R
  v=D[R]
  if v=='seed':
   seed(R);numbers['seed']+=1
  elif v=='open':
   assert len(R)<=2
   openings.add(R);numbers['geometry']+=1
  elif isinstance(v,str)and v.startswith('T'):
   j=int(v[1:])
   if j==100:j=102
   assert contained(R,S[j]);numbers['tiling']+=1
  elif v and v[0]=='cross':
   cross(R,v);numbers['cross']+=1
  else:
   todo.append((p,R))
   X=set()
   if v=='dead':numbers['dead']+=1
   else:
    assert type(v)is list and v
    numbers['split']+=1;numbers['children']+=len(v)
    for h,Z in v:
     k,C,child=expand(R,state,h,Z)
     assert k not in X
     X.add(k);queue[C]=child
    if len(v)==1 and len(regressions)<8:regressions.append((R,state,h,Z))
   denied.append(X)
 assert seen==set(D)
 exhaust(todo,denied)
 print('PASS',len(seen),'proof nodes',sorted(numbers.items()))
 assert numbers==dict(children=3772,cross=645,dead=618,geometry=13,seed=1,split=2455,tiling=2363)
 for R,state,h,Z in regressions:
  p=state[0]
  reject(lambda:expand(R,state,h,Z[1:]))
  reject(lambda:exhaust([(p,R)],[set()]))
 assert len(regressions)==8
 for r in list(starts)[:6]:
  reject(lambda:seed(r))
  reject(lambda:cross(r,['cross',0,1]))
 print('PASS 28 branch and terminal controls')
 rows=[json.loads(s)for s in (base/'open.jsonl').read_text().splitlines()]
 assert len(rows)==len(openings)and {tuple(map(tuple,R))for p,q,o,R,more in rows}==openings
 for p,q,o,R,more in rows:
  assert len(o)==len(set(o)) and set(o)==set(p)
  assert tuple(sorted(wedges(p,o,q,tuple(form(h)for h in more))))==tuple(map(tuple,R))
 return rows
if __name__=='__main__':
 S=models()
 controls()
 first=initial(Path(sys.argv[1])/'open',S)
 check(loadcuts(),first,S)
 print('PASS reduction')

