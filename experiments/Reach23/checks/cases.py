"""Check complete joint referrals from a regenerated canonical stream."""
from data import *
from third import *
from branch import *
from copy import deepcopy
import gzip
orders=list(map(int,(OUT/'orders').read_text().split()))
assert orders in ([21,22,23],[24])
def catalogue(n):
 src=BASE/'source'/f'{n}iamond_2up.txt'
 lines=src.read_text().splitlines();assert len(lines)%2==0
 C={}
 for i in range(0,len(lines),2):
  a,b=map(int,re.fullmatch(r'\s*Hc = (\d+) Hh = (\d+)\s*',lines[i+1]).groups())
  S=published(lines[i])
  k=trace(S)
  assert len(S)==n and k not in C and 0<=a<=b
  C[k]=[f'{n}-{i+1}',a,b,S]
 return C
def halo_cases(A,L):
 # Any even copy added around the initial even ring has at least
 # one registered path of length <= 2 and would need saturation.
 # Retain the odd copies only as simultaneous blockers.
 report=[]
 for i in inds(L[1]):
  for z,W in A.extend(i,L[0]):
   R=[Q for Q,g in W.items()if even(g)]
   X=set().union(*W);H=halo(set().union(*R))-X
   T=Covers(A.P,H,X)
   assert next(T.enum(),None)is None
   report.append([i,z,len(W),len(R),len(H),len(T.T),T.total])
 assert report
 return report
def validate(row,k,n,z,exe,tally):
 q,P=unpack(row)
 assert q==k==trace(P)and len(P)==n
 disk(P)
 A=Lift(P,run(exe,row))
 d=z['lift']
 assert set(d)=={'bodies','counts','B2_sha256','higher','odd_stars'}
 L=A.verify(d,tally)
 allowed={'lift'}
 pair=None;proofs={};layers=[];sizes=[]
 if len(L)>=2 and L[1]:
  if 'third'in z:
   allowed.add('third')
   result=verifythird(A,L,z['third'],tally)
   proofs['third']=result
   if result in ('strict','outer only'):
    pair=[3,3]if result=='strict'else[2,3]
    layers=z['third']['strict'if pair==[3,3]else'outer']
    sizes=list(map(len,layers))
  if 'no3'in z:
   allowed.add('no3');assert not pair
   proofs['no3']=refute(A,L,z['no3'],3)
  if 'halo'in z:
   allowed.add('halo');assert z['halo']is True and not pair
   proofs['halo']=halo_cases(A,L)
  assert proofs
 if len(L)>2 and L[2]:
  assert pair and 'no4'in z
  allowed.add('no4')
  proofs['no4']=refute(A,L,z['no4'],4)
 else:assert not L[-1]
 assert set(z)==allowed
 return A,L,P,pair,sizes,proofs,layers
def reject(fn):
 try:fn()
 except (AssertionError,KeyError,IndexError,TypeError,ValueError):return
 raise ValueError('accepted a corrupted result')
def controls(A,L,z,layers):
 d=z['lift'];count=0
 for name in ('odd_stars','B2_sha256','counts','bodies'):
  x=deepcopy(d)
  if name=='odd_stars':x[name].append(-1)
  elif name=='bodies':x[name].append(list(I))
  else:x[name]=x[name][:-1]
  reject(lambda:A.verify(x,Counter()));count+=1
 if layers:
  for level in range(1,4):
   x=deepcopy(layers);del x[level][0]
   reject(lambda:check_layers(A.P,x,3,outer=True));count+=1
  if 'outer'in z['third']:
   reject(lambda:check_layers(A.P,layers,3));count+=1
 for name,depth in [('no3',3),('no4',4)]:
  if name not in z:continue
  poses,groups=z[name]
  reject(lambda:refute(A,L,[poses,groups[:-1]],depth));count+=1
  bad=deepcopy(groups);bad[0][1][0][2]=0
  reject(lambda:refute(A,L,[poses,bad],depth));count+=1
 return count
def test(exe,n):
 C=catalogue(n)
 D={k for k,(tag,a,b,S)in C.items()if b>=3}
 rows=(OUT/f'{n}.checked').read_text().splitlines(keepends=True)
 assert len(rows)==len(set(rows))and rows
 ledger=[];tally=Counter();cnt=Counter();roots=set();bad=0
 with gzip.open(OUT/f'{n}.cases.gz','rt')as f:
  for row,(k,z)in zip(rows,map(json.loads,f),strict=True):
   assert k not in roots;roots.add(k)
   A,L,P,pair,sizes,h,layers=validate(row,k,n,z,exe,tally)
   bad+=controls(A,L,z,layers)
   tag=None;back=None
   if k in C:
    tag,a,b,S=C[k]
    back=to_frame(P,S);assert image(back,P)==S
   if pair:
    D.remove(k);assert pair==[a,b]
    cnt[tuple(pair)]+=1
   else:
    assert k not in D;cnt['below']+=1
   summary=[k,tag,z['lift']['counts'],len(A.odd),pair,sizes,back,h]
   ledger.append(summary)
   print('PASS',n,k,tag,summary[2],pair,sizes,sorted(h),flush=True)
   purge()
 assert not D
 info=dict(order=n,total=len(rows),rejections=bad,statistics=tally,below3=cnt['below'],outer3=cnt[2,3],strict3=cnt[3,3],ledger=ledger)
 print('PASS',n,'all referrals',len(rows),'without third',cnt['below'],'outer only',cnt[2,3],'strict',cnt[3,3],bad,'corruptions')
 return info
if __name__=='__main__':
 target=Path(sys.argv[2])
 for n in orders:
  x=test(sys.argv[1],n)
  (target/f'{n}.ledger.json').write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
