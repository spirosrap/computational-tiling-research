"""Independent local tests in the original public frame, including every
registered pose and the simultaneous continuum relaxation."""
from data import *
from direct import *
import hashlib
from pathlib import Path
NAMES=('15-93','17-125','20-205','20-273','22-33','24-129')
def source(z,tag,catalog=None):
 n,l=map(int,tag.split('-'))
 assert z['id']==tag and z['lines']==[l,l+1]and l%2==1
 assert z['filename']==f'{n}iamond_2up.txt'
 raw=z['source'];assert len(raw)==2 and raw[1]=='Hc = 1 Hh = 2'
 if catalog:
  b=(Path(catalog)/z['filename']).read_bytes()
  assert hashlib.sha256(b).hexdigest()==z['sha256']and b.decode().splitlines()[l-1:l+1]==raw
 P=published(raw[0]);assert len(P)==n and P==body(z['P']) and trace(P)==z['word']
 disk(P);return P
def third(a,L):
 # At each center test the actual union of all physical placements.
 B=[{a.T}|{a.tile[i]for i in r} for r in L]
 def clash(A,B):return any(t!=u and t&u for t in A for u in B)
 records=[]
 for h,r in enumerate(L):
  start=B[h]
  menu=[]
  for j in r:
   opts=[]
   for i,P in enumerate(B):
    W={image(a.g[j],T)for T in P}
    if not clash(start,W):opts.append((i,W))
   menu.append((j,opts))
  menu.sort(key=lambda t:(len(t[1]),t[0]))
  def visit(q,T):
   assert q<len(menu),'A complete simultaneous assignment remains'
   c,m=menu[q]
   ans=[]
   for i,W in m:
    if not clash(T,W):ans.append([i,visit(q+1,T|W)])
   return [c,ans]
  records.append({'choices':[[c,[i for i,_ in m]]for c,m in menu],'tree':visit(0,start)})
 return records
def unit(P,X,tree):
 # Independently derive each remainder by pinning every oriented source
 # face to the queried face and applying a whole-copy overlap check.
 H=halo(X);prep=fresh(P)
 count=Counter()
 @lru_cache(None)
 def cover(t):
  a,b,h=t;pos=set()
  for _,Q in prep:
   for i,j,s in Q:
    if s==h:pos.add(frozenset((u-i+a,v-j+b,r)for u,v,r in Q))
  return [Q for Q in pos if Q.isdisjoint(X)]
 def walk(Y,node):
  raw,edges=node
  assert intseq(raw,3)
  t=tuple(raw)
  assert t in H and t not in Y
  C={q for q in cover(t)if q.isdisjoint(Y)}
  count['rows']+=1
  if not C:count['empty']+=1
  for g,c in edges:
   q=image(pose(g),P)
   assert q in C;C.remove(q)
   B=Y|q
   count['trials']+=1
   if type(c)is int:
    assert c>0 and c%len(P) and any(len(v)==c for v in cavities(B))
    count['permanent cavities']+=1
   else:walk(B,c)
  assert not C
 walk(X,tree)
 cover.cache_clear()
 return dict(count)
def one(z,tag,catalog=None):
 P=source(z,tag,catalog)
 R=scale(P)
 w=z['strict_doubled']
 a=check_layers(R,w,2)
 out=check_layers(P,z['registered'],2,outer=True)
 assert all(even(g)for L in w[:2]for g in L)
 shifted=[pose(g)for g in w[2]if not even(g)]
 assert len(shifted)in (1,2)
 # A pair of shifted copies in these specific examples is separated.
 X=set().union(*(image(tuple(g),R)for L in w[:2]for g in L))
 marks=[sorted(points(X)&points(image(g,R)))for g in shifted]
 for g,h in combinations(shifted,2):assert not points(image(g,R))&points(image(h,R))
 for mesh in (1,2):
  T=P if mesh==1 else R
  A=Local(T,mesh==2)
  L=A.necessary()
  assert len(L)==len(z['cuts'])and all(even(A.g[j]) for s in L for j in s if mesh==2)
  Q=[frozenset(A.tile[j]for j in s)for s in L]
  if mesh==1:
   assert frozenset(image(pose(g),T)for g in z['registered'][1])in Q
   Q0=[frozenset(map(scale,W))for W in Q]
   cuts=[]
   for W,tree in zip(Q,z['cuts'],strict=True):
    U=T.union(*W);disk(U)
    cuts.append(unit(T,U,tree))
   reg=dict(raw=len(A.g),stars=A.exported(L),cuts=cuts,stats=dict(A.stats))
  else:
   assert Q0==Q or set(Q0)==set(Q)
   assert frozenset(image(pose(g),T)for g in w[1])in Q
   real=dict(raw=len(A.g),stars=A.exported(L),no_three=third(A,L),stats=dict(A.stats))
 return dict(id=tag,strict=a,outer=out,offgrid=shifted,contact_half_units=marks,registered=reg,euclidean=real)
def verify(tag,catalog=None):
 z=read(OUT/(tag+'.json'));r=one(z,tag,catalog)
 assert json.loads(json.dumps(r))==read(OUT/(tag+'.proof.json'))
 print(tag,r['strict'],r['outer'],'shifted',len(r['offgrid']),'raw',r['registered']['raw'],r['euclidean']['raw'],'stars',len(r['registered']['stars']),'trials',sum(c['trials']for c in r['registered']['cuts']),flush=True)
 purge()
if __name__=='__main__':
 assert len(sys.argv)<=2
 for t in NAMES:verify(t,sys.argv[1]if len(sys.argv)>1 else None)
 print('PASS six registered and arbitrary classifications')
