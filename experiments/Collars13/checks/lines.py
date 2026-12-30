"""Generate an exact partition of the remaining length ranges and test all outcomes."""
from fractions import Fraction as Q
from itertools import combinations
from collections import Counter
from pathlib import Path
import json,sys
import algebra as a, tiles as t, reduction
if not __debug__:raise RuntimeError('Enable assertions')
def walls(A,B):
 # Components at both generators of each form. Relative comparisons
 # across one corner match use a sum of two such forms.
 V=t.polygon(A)[:-1];W=t.polygon(B)[:-1];pool=set()
 for i in range(13):
  for j in range(13):
   u,v=t.dif(V[i],V[j]);x,y=t.dif(W[i],W[j])
   pool.update(((u,x),(v,y),(u+v,x+y)))
 cuts=set()
 for f in pool:
  for g in pool:
   r,s=t.add(f,g)
   if r*s<0:cuts.add(Q(r,r-s))
 return sorted(cuts),pool
def check_order(A,B,cuts):
 # A second construction directly follows the ordered axes through
 # each native subpath and compares every pair of projected differences.
 def axis(C):
  x=y=0;L=[]
  for n,(u,v)in zip(C,((1,-1),(1,0),(1,-1),(1,0),(0,1),(-1,0),(-1,1),(0,1),(-1,1),(-1,0),(0,-1),(-1,0),(0,-1))):
   L.append((x,y,x+y));x+=u*n;y+=v*n
  assert x==y==0
  return [a-b for i in range(3)for a in [z[i]for z in L]for b in [z[i]for z in L]]
 F=sorted(set(zip(axis(A),axis(B),strict=True)))
 zeros=set()
 for (u,x),(v,y)in combinations(F,2):
  if x>y and u<v:zeros.add(Q(v-u,v-u+x-y))
 assert sorted(zeros)==cuts
def slice_at(A,B,r):
 n=r.numerator;m=r.denominator
 return t.primitive([(m-n)*i+n*j for i,j in zip(A,B,strict=True)])
def cells(R):
 if len(R)==1:
  yield R;return
 A,B=R
 cuts,X=walls(A,B);check_order(A,B,cuts)
 start=slice_at(A,B,Q(0))
 for r in cuts:
  end=slice_at(A,B,r)
  yield start,end
  yield end,
  start=end
 yield start,B
def valid(p,C):
 mid=[sum(col)for col in zip(*C,strict=True)]
 assert min(mid)>0 and t.polygon(mid)[-1]==(0,0)
 for i,j in combinations(range(13),2):
  vals=[v[i]-v[j]for v in C]
  assert min(vals)>=0 or max(vals)<=0
  if (p[i]==p[j])!=all(x==0 for x in vals):return False
 return True
def full_list(ends):
 X=[];skipped=[]
 for p,R in ends:
  assert all(len(v)==13 and min(v)>=0 and t.polygon(v)[-1]==(0,0)for v in R)
  for C in cells(R):
   if valid(p,C):X.append((p,C))
   else:skipped.append((p,C))
 return X,skipped
def controls():
 z=a.load('models.json')
 simple=[t.L]+[tuple(z[j-1]['example'])for j in (1,28,31,39,40)]
 bad=(7,22,13,2,2,5,4,15,23,3,5,9,19)
 return [('control',(C,)) for C in [*simple,bad]],[4]*len(simple)+[0]
def request(E):
 return ''.join(' '.join(map(str,[j,len(z),*(h for v in z for h in v)]))+'\n'for j,(p,z)in enumerate(E))
def report(X,output):
 Y,V=controls();D=a.checked()
 out=['index\tpattern\tleft ray\tright ray or point\tdecision\tanchors\taffine nodes\tmesh nodes']
 count=Counter()
 def text(x):return ' '.join(map(str,x))
 for j,((p,C),line)in enumerate(zip(X+Y,output.splitlines(),strict=True)):
  i,n,k,raw,f,g=map(int,line.split());assert i==j and len(C)==n
  if j>=len(X):
   assert k==V[j-len(X)];why='control '+str(k)
  else:
   count[n,k]+=1;assert 0<=k<=4 and raw>=0 and f>=0 and g>=0
   if k==4:
    ids=[q for q,(E,*_)in D.items()if a.contains(E,C)]
    assert ids==[31] and n==1
    why='T31'
   else:why='reject '+str(k)
  out.append('\t'.join([str(j),p,text(C[0]),text(C[1])if n==2 else'point',why,str(raw),str(f),str(g)]))
 assert count=={(2,2):58,(1,2):53,(1,3):13,(2,3):13,(1,4):1}
 print('PASS both exact placement programs',dict(count),'and',len(Y),'separate controls')
 return '\n'.join(out)+'\n'
def cases():
 _,ends=reduction.checked();X,Y=full_list(ends)
 assert len(X)==138
 print('PASS interval coverage,',len(X),'cells and',len(Y),'discarded forbidden ties')
 assert json.loads(json.dumps(Y))==a.load('ties.json')
 return X
if __name__=='__main__':
 X=cases();tmp=Path(sys.argv[1])
 if sys.argv[2]=='request':(tmp/'input').write_text(request(X+controls()[0]))
 else:
  assert sys.argv[2]=='report'
  assert report(X,(tmp/'output').read_text())==(a.root/'geometry.tsv').read_text()
