"""Independent proof replay from local public coordinates, optionally with
a second complete K2 generation by matching faces instead of vertices."""
from data import *
from direct import *
from double import *
import time
def validate(k,P,r,binary,second):
 d=r['tag'];a,l=map(int,d.split('-'))
 assert len(P)==a and trace(P)==k and image(pose(r['public']),P)==published(r['raw'])
 disk(P)
 A=Lift(P,run(binary,r['row']+'\n'))
 assert A.F==[pose(g)for g in r['g']]and A.S==list(map(tuple,r['stars']))and A.odd==r['odd']
 assert not A.filter(A.all)and r['K3']==[]
 if second:
  D=Local(A.P,True)
  assert {frozenset(A.Q[j]for j in s)for s in A.S}=={frozenset(D.tile[t]for t in s)for s in D.necessary()}
 return A
def verify(r,binary,second=False):
 k,P=unpack(r['row'])
 A=validate(k,P,r,binary,second)
 assert all(even(pose(g))for L in r['registered']for g in L)
 check_layers(A.P,r['registered'],2,outer=True)
 t=check_dag(A,r['unshifted_first'])
 t.update({'shapes':1,'stars':len(A.S),'odd':len(A.odd)})
 return k,t
if __name__=='__main__':
 data=json.load(gzip.open(OUT/'resolved.gz'))
 t=Counter();start=time.monotonic();seen=set()
 for j,r in enumerate(data):
  try:k,h=verify(r,sys.argv[1],len(sys.argv)>2)
  except Exception:
   print('fail at',j,r['tag'],flush=True);raise
  assert k not in seen;seen.add(k)
  t+=h
  purge()
  if j%40==0:print(j,r['tag'],round(time.monotonic()-start,2),t['clauses'],flush=True)
 print('PASS',t,flush=True)
