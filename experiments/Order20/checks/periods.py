"""Translate the positive HNF certificates to unit-triangle data. Reject every unmatched key."""
from data import *
import gzip
def raw():
 last=''
 with gzip.open(OUT/'periods.jsonl.gz','rt')as f:
  for row in f:
   k,G=json.loads(row)
   assert k>last and k.startswith('P_') and set(k[2:])<=set('01234')
   assert set(G)=={'hnf','maps'}and 1<=len(G['maps'])<=12
   last=k;yield k,G
def labels(dest):
 with open(dest,'w')as f:
  for k,G in raw():print('P',k[2:],file=f)
  for l in (OUT/'high.txt').open():print('H',l.split()[1],file=f)
def confirm(src,output):
 H={unpack(l)[0]:l for l in (OUT/'high.txt').open()}
 # Store short ASCII geometry records. No use of an orbit count as proof of a tiling.
 n=Counter();d=Counter();positive={}
 for row in open(src):
  k='P_'+row.split(maxsplit=2)[1]
  if k in H:
   assert H.pop(k)==row
  else:
   assert k not in positive;positive[k]=row
 assert not H
 with open(output,'w')as z:
  for k,g in raw():
   key,P=unpack(positive.pop(k))
   assert key==k;check_period(P,g)
   m=len(g['maps']);n[len(P)]+=1;d[m]+=1
   # The next checker reconstructs the actual periodic contact graph.
   # Use triangle triples in the affine images, with independent mesh indexing.
   print(k,len(P),*g['hnf'],m,*(a for t in g['maps']for c in sorted(image(pose(t),P))for a in c),file=z)
 assert not positive
 print('PASS',sum(n.values()),'periods by order',sorted(n.items()))
 print('PASS periods by number of representatives',sorted(d.items()))
if __name__=='__main__':
 if sys.argv[1]=='labels':
  assert len(sys.argv)==3
  labels(sys.argv[2])
 else:
  assert sys.argv[1]=='confirm'and len(sys.argv)==4
  confirm(*sys.argv[2:])

