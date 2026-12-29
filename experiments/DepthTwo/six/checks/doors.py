"""Which first rings, shifted contacts and orientations are forced?
The necessary lists come from six.py in the public coordinate frame."""
from six import *
from double import *
import edges
def double(g):return pose(list(g[:4])+[2*z for z in g[-2:]])
def conjugate(g,h):return action(g,action(h,inverse(g)))
def parity(g):return g[4]%2,g[5]%2
def prove(tag,a,binary=None,output=True):
 z=read(OUT/(tag+'.json'));u=read(OUT/(tag+'.proof.json'))
 Q=source(z,tag);raw=edges.triangles(z['source'][0])
 key,T=unpack(a['row']);assert key==trace(T)==trace(Q)
 f=pose(a['public']);assert image(f,T)==Q
 B=double(f);R=scale(Q);P=scale(T)
 A=type('Geometry',(),{})()
 A.P=P;A.F=[pose(g)for g in a['g']];A.S=a['stars'];A.odd=[]
 assert all(map(even,A.F))
 assert all(type(j)is int and 0<=j<len(A.F)for s in A.S for j in s)
 assert all(s==sorted(set(s))for s in A.S)
 assert {j for s in A.S for j in s}==set(range(len(A.F)))
 assert len(set(image(g,P)for g in A.F))==len(A.F)
 images=[frozenset(image(B,image(A.F[j],P))for j in s)for s in A.S]
 public=[frozenset(image(pose(g),R)for g in s)for s in u['euclidean']['stars']]
 assert len(set(images))==len(A.S)and set(images)==set(public)
 if binary:
  pairs=[z for x,y,k in sorted(Q) for z in (3*x+1+k,3*y+1+k)]
  row=' '.join(map(str,['P',key[2:],len(Q),0,*pairs]))+'\n'
  C=Lift(Q,run(binary,row))
  assert not C.odd and not C.filter(C.all)
  assert set(public)=={frozenset(C.Q[j]for j in s)for s in C.S}
  assert len(public)==len(C.S)
  assert C.P==R
 opens=[i for i,_,_ in a['witnesses']]
 assert opens==sorted(set(opens))and all(type(i)is int and 0<=i<len(images)for i in opens)
 closed=[i for i in range(len(images))if i not in opens]
 tall=check_dag(A,a['blocked'],roots=closed)
 def test(i,G):
  profile=check_layers(P,G,2)
  F=[[list(conjugate(B,pose(g)))for g in L]for L in G]
  assert profile==check_layers(R,F,2)
  assert frozenset(image(pose(g),R) for g in F[1])==images[i]
  U=[image(pose(g),P)for g in G[2]if not even(g)]
  for q,v in combinations(U,2):assert not points(q)&points(v)
  return profile,F
 exhibit={}
 assert all(i in opens for i,*_ in a['cuts'])
 for i,G,shifts in a['witnesses']:
  profile,F=test(i,G)
  assert shifts==[g for g in G[2]if not even(g)]
  assert len(shifts)==(2 if tag=='24-129'else 1)
  assert len({parity(g)for g in shifts})==len(shifts)
  X=R.union(*images[i]);V=points(X)
  choices=[]
  for j,opts,h,ws in a['cuts']:
   if j!=i:continue
   assert opts and len(ws)==len(opts)
   assert opts[0]==shifts[len(choices)] and all(parity(g)==parity(opts[0])for g in opts)
   bodies={image(pose(g),P)for g in opts};assert len(bodies)==len(opts)
   # Each alternative can be the only listed choice used. No
   # condition is imposed on other axes in the impossibility proof.
   tall+=check_dag(A,h,reject=opts,roots=[i])
   section=[]
   for g,w in zip(opts,ws,strict=True):
    assert not even(pose(g))
    test(i,w)
    assert len([q for q in w[2]if not even(q)])==len(shifts)
    assert {image(pose(u),P)for u in w[2]}&bodies=={image(pose(g),P)}
    c=conjugate(B,pose(g))
    marks=sorted(V&points(image(c,R)))
    assert marks and len(marks)==(3 if tag in ('15-93','17-125')else 1)
    if len(marks)==1:assert not (marks[0][0]|marks[0][1])&1
    else:
     for p,q in zip(marks,marks[1:]):
      assert meet(p)&meet(q)&X and meet(p)&meet(q)&image(c,R)
    section.append([c,marks])
   choices.append(section)
  assert len(choices)==len(shifts)
  if tag=='24-129':
   assert list(map(len,choices))==[2,2]
   for pair in product(*choices):
    w=F[:2]+[[q for q in F[2]if even(q)]+[list(q)for q,_ in pair]]
    assert check_layers(R,w,2)==profile
    edges.test(raw,w,True)
    g,h=(q for q,_ in pair)
    assert parity(g)!=parity(h)
    assert not points(image(g,R))&points(image(h,R))
  edges.test(raw,F,True)
  exhibit[i]={'public_star':public.index(images[i]),'profile':profile,'maps':F,'mandatory':choices}
 if output:print(tag,'viable',opens,'blocked',closed,'groups',[list(map(len,q['mandatory']))for q in exhibit.values()],'clauses',tall['clauses'],flush=True)
 return {'viable':exhibit,'blocked':closed,'tally':dict(tall)}
def collect(binary=None):
 a=read(OUT/'doors.json');assert set(a)==set(NAMES)
 records={}
 for tag in NAMES:
  records[tag]=prove(tag,a[tag],binary);purge()
 return json.loads(json.dumps(records))
if __name__=='__main__':
 assert len(sys.argv)<=2
 x=collect(sys.argv[1]if len(sys.argv)>1 else None)
 assert x==read(OUT/'minimal.json')
 print('PASS necessary nonintegral contacts and sharp minima')
