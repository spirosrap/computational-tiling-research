"""Disjoint half-grid covers of selected halo triangles. No angular-state table."""
from joint import *
def fresh(P):
 return [(m,image(m+(0,0),P))for m in M]
def align(P,H,X,prepared=None):
 # Candidate independent of its demands. Anchor at each mandatory microcell.
 # Use all twelve linear maps, and every same-polarity source cell.
 opts={}
 if prepared is None:prepared=fresh(P)
 for m,Y in prepared:
  shifts={(x-u,y-v)for x,y,k in H for u,v,h in Y if k==h}
  for a,b in shifts:
   if any((u+a,v+b,z)in X for u,v,z in Y):continue
   T=frozenset((u+a,v+b,z)for u,v,z in Y)
   g=m+(a,b)
   opts[T]=min(g,opts.get(T,g))
 return opts
class Covers:
 def __init__(self,P,H,X,prepared=None):
  D=align(P,H,X,prepared)
  self.T=sorted(D,key=sorted);self.maps=[D[t]for t in self.T]
  self.H=sorted(H);idx={t:i for i,t in enumerate(self.H)}
  occ=defaultdict(int)
  for i,T in enumerate(self.T):
   for t in T:occ[t]|=1<<i
  self.hits=[mask(idx[t]for t in T if t in H)for T in self.T]
  self.rows=[occ[t]for t in self.H]
  self.ban=[]
  for T in self.T:
   b=0
   for t in T:b|=occ[t]
   self.ban.append(b)
  self.total=0
 def enum(self):
  def rec(rem,free,stack):
   self.total+=1
   if not rem:
    yield tuple(sorted(stack));return
   z=min((self.rows[t]&free for t in inds(rem)),key=int.bit_count)
   for i in inds(z):yield from rec(rem^self.hits[i],free&~self.ban[i],stack+[i])
  yield from rec((1<<len(self.H))-1,(1<<len(self.T))-1,[])
def verify_motif(P,k,maps,prepared=None):
 assert intseq([k],1) and 0<k<=len(maps)
 tiles=[];X=set()
 for g in maps:
  assert even(pose(g));t=image(tuple(g),P)
  assert t.isdisjoint(X);X.update(t);tiles.append(t)
 H=halo(set().union(*tiles[:k]))-X
 trial=Covers(P,H,X,prepared)
 assert next(trial.enum(),None)is None
 return len(H),len(trial.T),trial.total
if __name__=='__main__':
 for line in open(sys.argv[1]):
  k,P=decode(line);Y=scale(P);orients=fresh(Y)
  fn=Path(sys.argv[2])/('motifs_'+str(len(P))+'.txt')
  for j,row in enumerate(open(fn)):
   c,n,*v=map(int,row.split())
   assert 6*n==len(v)
   g=[tuple(v[i:i+6])for i in range(0,len(v),6)]
   print(k,j+1,c,n,*verify_motif(Y,c,g,orients),flush=True)
