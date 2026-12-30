"""Verify two-corona cases after the necessary angular tests.
Every newly accepted outer witness is checked physically. Every even
first star and every mixed first star must be accounted for separately."""
from mixed import *
from direct import Local
from copy import deepcopy
import gzip
from hashlib import sha256
settings=read(OUT/'config.json')
orders=settings['orders']
assert orders in ([20,21,22,23],[24])
def catalogue(n):
 C={}
 for u in ([7,*range(9,21)]if n==20 else[n]):
  file=BASE/'source'/f'{u:02d}iamond_{0 if u<=12 else 2}up.txt'
  lines=file.read_text().splitlines()
  assert len(lines)%2==0
  for i in range(0,len(lines),2):
   a,b=map(int,re.fullmatch(r'\s*Hc = (\d+) Hh = (\d+)\s*',lines[i+1]).groups())
   if b<2:continue
   S=published(lines[i]);k=trace(S)
   assert k not in C and len(S)==u and 1<=a<=b
   C[k]=[f'{u}-{i+1}',a,b,S]
 return C
def reject(fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,IndexError,TypeError):return
 raise ValueError('corrupted input passed')
def disprove(A,i,z,strict):
 if not strict:
  assert all(j<0 or j==1 for a,G in z[1] for j,*_ in G)
 return check_dag(A,z,roots=[i])
def phase_failure(A,i,z):
 # No final area or other final hole tests when Hh is being excluded.
 h=check_mixed(A,i,z)
 assert not h['area']
 return h
def check_layer(A,i,levels,outer):
 assert set(A.around(I,i))-{A.P}=={image(pose(g),A.P)for g in levels[1]}
 return check_layers(A.P,levels,2,outer=outer)
def independent(A):
 B=Local(A.P,True)
 x={frozenset(A.Q[j]for j in s)for s in A.S}
 y={frozenset(B.tile[j]for j in s)for s in B.necessary()}
 assert x==y
def all_second(A,i):
 R=A.around(I,i)
 X=set().union(*R);V=points(X)
 disk(X)
 H=Covers(A.P,halo(X),X)
 count=Counter();obligatory=None;fixed=None;sites=Counter()
 for opts in H.enum():
  odd={j for j in opts if not even(H.maps[j])}
  assert odd
  hits=tuple(sorted(tuple(sorted(points(H.T[j])&V))for j in odd))
  assert all(hits)
  sites[hits]+=1
  count[len(opts),len(odd),sum(len(v)==1 for v in hits)]+=1
  obligatory=odd if obligatory is None else obligatory&odd
  points_only={v[0]for v in hits if len(v)==1}
  fixed=points_only if fixed is None else fixed&points_only
 assert count
 return dict(visits=H.total,total=sum(count.values()),frontier=len(H.H),donors=len(H.T),histogram=sorted(count.items()),sites=sorted(sites.items()),fixed_points=sorted(fixed),required_maps=[H.maps[j] for j in sorted(obligatory)])
def check_outside(row,k,P,A,z,M,T,ind,seen):
 assert z['row']==row.strip()and A.F==[pose(g)for g in z['g']]
 assert A.S==list(map(tuple,z['stars']))and A.odd==z['odd']and A.S
 assert not z['leaks']
 if ind:independent(A)
 candidates=[i for i in range(len(A.S))if i not in A.odd]
 T['outside keys']+=1;T['states']+=len(A.S);T['shifted first']+=len(A.odd)
 T['with shifted first']+=int(bool(A.odd))
 for i in candidates:
  assert not has_hole(set().union(*A.around(I,i)))
 if A.odd:
  entries,failures=M.pop(k)
  assert failures==[]and [i for i,t in entries]==A.odd
  for i,t in entries:
   stats=phase_failure(A,i,t)
   for name,count in stats.items():T['mixed '+name]+=count
   if 'odd'not in seen:
    reject(lambda:phase_failure(A,i,['area',None]));T['controls']+=1;seen.add('odd')
 assert list(map(int,z.get('open',{})))==candidates
 assert list(map(int,z.get('verified',{})))==candidates
 positive=[i for i in candidates if z['open'][str(i)]]
 assert list(map(int,z.get('strict',{})))==positive==list(map(int,z.get('extra',{})))
 detail=[]
 for i in candidates:
  key=str(i);out=z['open'][key];proof=z['verified'][key]
  assert out in (0,2)
  if not out:
   S=disprove(A,i,proof,False)
   if 'remove'not in seen:
    bad=deepcopy(proof);bad[1].clear()
    reject(lambda:disprove(A,i,bad,False))
    bad=deepcopy(proof);bad[1][0][1][0][0]=2
    reject(lambda:disprove(A,i,bad,False));T['controls']+=2;seen.add('remove')
   for name,count in S.items():T['outer '+name]+=count
   continue
  sizes=check_layer(A,i,proof,True)
  assert z['strict'][key]==0
  h=z['extra'][key]
  S=disprove(A,i,h,True)
  for name,count in S.items():T['strict '+name]+=count
  for level in [1,2]:
   bad=deepcopy(proof);del bad[level][0]
   reject(lambda:check_layer(A,i,bad,True));T['controls']+=1
  reject(lambda:check_layer(A,i,proof,False));T['controls']+=1
  reject(lambda:disprove(A,i,h,False));T['controls']+=1
  detail.append(dict(root=i,sizes=sizes,witness=proof,strict_cut=h,options=all_second(A,i)))
 if not positive:return
 if not ind:independent(A)
 # Alternative first-star enumeration, this time on a unit mesh.
 B=Local(P,False)
 for ids in B.necessary():
  X=set(P).union(*(B.tile[j]for j in ids))
  if not has_hole(X):assert next(Covers(P,halo(X),X).enum(),None)is None
 assert not A.filter(A.all)
 assert all(even(pose(g))for g in detail[0]['witness'][1])
 T['new shapes']+=1;T['positive first stars']+=len(positive)
 return dict(key=k,faces=sorted(P),n=len(P),k2=len(A.S),odd=A.odd,answers=detail)
def audit(n,work,binary,ind):
 C=catalogue(n);C0=len(C)
 pub=read(OUT/f'{n}.published.json')
 M=read(OUT/f'{n}.mixed.json')
 high=(OUT/f'{n}.high.txt').read_text().splitlines(keepends=True)
 table=(OUT/f'{n}.k2').read_text().splitlines()
 with gzip.open(OUT/f'{n}.extra.gz','rt')as f:extra=iter(map(json.loads,f.read().splitlines()))
 seen=set();tested=set();result=[];T=Counter()
 for u,(row,line)in enumerate(zip(high,table,strict=True)):
  k,P=unpack(row)
  assert trace(P)==k and k not in tested and (len(P)<=20 if n==20 else len(P)==n)
  tested.add(k);disk(P)
  tag,raw,plain,total=line.split()
  raw,plain,total=map(int,[raw,plain,total])
  assert k==tag and 0<=plain<=total and raw>0
  if k in C:
   lab,a,b,S=C.pop(k)
   assert image(to_frame(P,S),P)==S and plain
   T['catalogue '+str(a)+'/'+str(b)]+=1
   if a==b==2:
    X=pub.pop(k)
    assert all(even(pose(g))for L in X for g in L)
    check_layers(scale(P),X,2)
    if 'pub'not in seen:
     bad=deepcopy(X);bad[2].append(bad[1][0])
     reject(lambda:check_layers(scale(P),bad,2));T['controls']+=1;seen.add('pub')
  elif total:
   A=Lift(P,run(binary,row))
   assert len(A.S)==total and total-len(A.odd)==plain
   answer=check_outside(row,k,P,A,next(extra),M,T,ind,seen)
   if answer:
    result.append(answer)
    print('PASS additional',k,len(P),[(e['sizes'],e['options']['total'])for e in answer['answers']],flush=True)
  else:
   T['no K2']+=1
   if ind:independent(Lift(P,[]))
  if u%200==0:
   print('progress',n,u,len(high),'additional',len(result),flush=True)
  if u%30==0:purge()
 assert not C and not M and not pub and next(extra,None)is None
 assert len(high)==C0+T['outside keys']+T['no K2']
 T['catalogue']=C0;T['referrals']=len(high)
 print('PASS',n,'catalogue',C0,'empty',T['no K2'],'outside',T['outside keys'],'additional',len(result),'controls',T['controls'])
 (work/f'{n}.details.json').write_text(json.dumps(dict(stats=T,positive=result),sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':
 work,exe=map(Path,sys.argv[1:3])
 q=int(sys.argv[3]);assert q in orders
 audit(q,work,exe,len(sys.argv)>4)

