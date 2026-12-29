"""Verification of the 237 highest cases in the two-tip experiment. Uses exact vertex sets."""
import hashlib,subprocess,gc
from ledger import *
def scale(P):
 # Triangulate each doubled triangle using the three edge midpoints.
 Q=set()
 for t in P:
  a,b,c=sorted(vertices(t))
  S=[(u[0]+v[0],u[1]+v[1])for u,v in [(a,b),(b,c),(c,a)]]
  Q.add(code(set(S)))
  for i,(x,y) in enumerate((a,b,c)):
   Q.add(code({(2*x,2*y),S[i],S[i-1]}))
 assert len(Q)==4*len(P)
 return frozenset(Q)
def even(g):return not ((g[4]|g[5])&1)
def samekey(S):
 return hashlib.sha256(json.dumps(S,separators=(',',':')).encode()).hexdigest()
def run(exe,row):
 data=subprocess.run([str(Path(exe).resolve()),'--emit'],input=row,text=True,capture_output=True,check=True)
 stars=[]
 for line in data.stderr.splitlines():
  z,*v=map(int,line.split());assert z==2 and v and len(v)%6==0
  stars.append(tuple(pose(v[i:i+6])for i in range(0,len(v),6)))
 k,raw,bare,total=data.stdout.split()
 assert k=='T_'+row.split()[1] and int(total)==len(stars) and int(raw)>0
 assert int(bare)==sum(all(map(even,S))for S in stars)
 return stars
class Lift(Proof):
 def __init__(self,P,rows):
  self.P=scale(P);self.halo=halo(self.P)
  reps={};stars=[]
  for row in rows:
   known=set(self.P);s=[]
   for g in row:
    Q=image(pose(g),self.P)
    assert Q.isdisjoint(known) and not Q.isdisjoint(self.halo)
    assert Q not in reps or even(g)==even(reps[Q])
    known.update(Q);s.append(Q);reps[Q]=min(reps.get(Q,g),g)
   assert self.halo<=known
   stars.append(s)
  self.Q=sorted(reps,key=sorted)
  self.F=[reps[q]for q in self.Q]
  self.idx={t:i for i,t in enumerate(self.Q)}
  self.S=sorted(tuple(sorted(self.idx[t]for t in s))for s in stars)
  assert len(set(self.S))==len(self.S)
  self.solid=[tuple(q for q in s if even(self.F[q]))for s in self.S]
  self.odd=[i for i,s in enumerate(self.S)if self.solid[i]!=s]
  self.by=[mask(j for j,s in enumerate(self.S)if q in s)for q in range(len(self.Q))]
  self.all=(1<<len(self.S))-1
 def extend(self,i,L):
  W=self.around(I,i)
  for B,U in self.pack(W,[self.F[q]for q in self.solid[i]],L):
   yield tuple(sorted((self.F.index(g),j)for g,j in B)),U
 def filter(self,V):
  @lru_cache(None)
  def lim(q,p):
   T=self.P if p<0 else self.Q[p]
   return self.restrict(image(inverse(self.F[q]),T))
  def possible(i):
   for q in self.solid[i]:
    z=V&lim(q,-1)
    for p in self.S[i]:
     if p!=q:z&=lim(q,p)
    if not z:return False
   return next(self.extend(i,V),None)is not None
  Z=mask(i for i in inds(V)if possible(i))
  lim.cache_clear()
  return Z
 def layers(self,W):
  assert self.P in W and W[self.P]==I
  Z={t:points(t)for t in W}
  L=[{self.P}];remaining=set(W)-L[0]
  while remaining:
   A=set().union(*(Z[t]for t in L[-1]));R={t for t in remaining if Z[t]&A}
   assert R;L.append(R);remaining-=R
  return L
 def fifth(self,L,tally):
  assert not self.odd and L[3] and not L[4]
  witnesses=[]
  for i in inds(L[3]):
   tally['fifth roots']+=1
   for z,W in self.extend(i,L[2]):
    tally['second']+=1
    levels=self.layers(W);assert len(levels)==3
    partial=[]
    for plan,U in self.pack(W,[W[t]for t in levels[-1]],L[1]):
     tally['third']+=1
     front=self.layers(U);assert len(front)==4 and front[:-1]==levels
     assert next(self.pack(U,[U[t]for t in front[-1]],L[0]),None)is None
     partial.append(sorted(plan))
    witnesses.append([i,z,sorted(partial)])
  return json.loads(json.dumps(sorted(witnesses)))
 def verify(self,d,tally):
  assert d['odd_stars']==self.odd and [pose(t)for t in d['bodies']]==self.F
  assert d['B2_sha256']==samekey(self.S)
  L=[self.all]
  for key in d['higher']:
   assert L[-1]
   z=self.filter(L[-1]);assert list(inds(z))==key;L.append(z)
  assert [x.bit_count()for x in L]==d['counts'] and not L[-1] and len(L)<=5
  assert all(not (mask(self.odd)&z)for z in L[1:])
  if len(L)==5:assert self.fifth(L,tally)==d['d5']
  else:assert 'd5'not in d
  return L
def purge():
 Proof.restrict.cache_clear();image.cache_clear();gc.collect()
def allhigh(exe):
 counts=Counter();tally=Counter()
 with open('results/high.txt')as lines,gzip.open('results/joint.jsonl.gz','rt')as ledger:
  for row,(key,d) in zip(lines,map(json.loads,ledger),strict=True):
   k,P=decode(row);assert k==key
   A=Lift(P,run(exe,row));L=A.verify(d,tally)
   counts[len(L)+1]+=1
   if 'd5'in d:print(k,d['counts'],'assignments',len(d['d5']),flush=True)
   del A;purge()
 assert counts==Counter({3:80,4:153,5:2,6:2})
 print('PASS joint levels',sorted(counts.items()),dict(tally),flush=True)
if __name__=='__main__':allhigh(sys.argv[1])
