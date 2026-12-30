"""Verify positive models with exact subspaces, sign splits and six disk balls."""
from algebra import *
from copy import deepcopy
import json
# Equality blocks, then required sums, all in addition to closure.
spec={
 6:'AK BJ CI DE FH',7:'AK BJ CI EH FG',9:'BD FK GI',
 22:'BE CF GI D=A+J',23:'BE CF GJ HK',
 26:'BD FH E=A+J',29:'BD GI E=A+J',30:'BD GJ HK E=A+I',
 31:'BF CG DH IK E=A+J',36:'AE BD GI',38:'AD BE GI F=C+K',43:'AE BD H=F+K',
 49:'BI CHJ EK',50:'BJ CK EG FH',54:'AF BE CD HI J=A+B',55:'BI CH DG FK',
 101:'ABCDEFGHJ IK',102:'BFHJ CDEI',103:'AE BCDFHIJ GK',
 104:'BCDEFIJK',106:'AEFHI BCDJ B=A+K',107:'AE BDGJK FHI C=B+F',
 108:'AEJ BF CG DH IK B=D+I C=I+I'}
split={9:('AE',28,1),36:('FK',62,1),103:('AB',105,102)}
def same(a,b):
 return tuple((i==a)-(i==b)for i in 'ABCDEFGHIJK')
def relations(expr):
 eq=list(AXES)
 for g in expr.split():
  if '='in g:eq.append(form(g[0]+g[2]+g[4]))
  else:eq.extend(same(g[0],a)for a in g[1:])
 return t.row_basis(eq)[0]
def contained(R,E):
 return all(dot(v,h)==0 for v in R for h in E)
def positive(K,h,extra):
 v=tuple(dot(r,h)for r in K)
 assert v in list(zip(*K)) or (extra and v==tuple(dot(r,extra)for r in K))
def poly(C):
 # Exact winding parity at centroids, no external geometry package.
 t.simple(C);V=t.polygon(C);Z=set()
 X,Y=zip(*V)
 for i in range(min(X),max(X)):
  for j in range(min(Y),max(Y)):
   for h in (1,2):
    u,v=3*i+h,3*j+h;hit=False
    for (a,b),(x,y)in zip(V,V[1:]):
     if (3*b<v)!=(3*y<v)and (((3*a-u)*(y-b)+(v-3*b)*(x-a)>0)==(y>b)):hit=not hit
    if hit:Z.add((u,v))
 assert len(Z)==t.area(V)
 return Z
def torus(T,C):
 assert t.integer(C,11)
 R=T['r'];p=poly(C)
 X=[t.dot(row,C)for row in T['x']];B=X[:2];D=X[2:4]
 m=t.det(B,D)
 assert m>0 and 2*m==len(R)*len(p)
 tiles=set()
 for k,A in enumerate(R):
  a,b=X[4+2*k:6+2*k]
  for Z in p:
   u,v=t.act(A,Z)
   assert u%3==v%3 and u%3
   z=u//3+a,v//3+b
   tag=t.det(z,D)%m,t.det(B,z)%m,u%3
   assert tag not in tiles
   tiles.add(tag)
 assert len(tiles)==2*m
 return m

def template(T,c):
 assert t.integer(c,11)and t.simple(c)
 E,H,L=t.check(T)
 torus(T,c)
 assert contained([c],E)and all(dot(c,h)>0 for h in H)
 return E,H,L
def data():
 return {int(k):v for k,v in json.loads((base/'models.json').read_text()).items()}
def models(witness=False):
 W=data()
 assert set(W)==set(spec)|{1,28,62,105}
 A={i:template(T,c)for i,(c,T)in W.items()}
 assert len(spec)==23
 cuts={1:(),28:same('E','A'),62:same('K','F'),105:same('B','A')}
 for j,(pair,u,v)in split.items():
  h=same(*pair);cuts[j]=h
  E=A[j][0];assert E==A[u][0]
  assert contained(t.row_basis(E+(h,))[1],A[v][0])
  assert cuts[u]==tuple(-x for x in h)
 for j,(E,H,L)in A.items():
  if j in spec:
   assert E==relations(spec[j])
   assert all(not contained(t.row_basis(E)[1],A[q][0]) for q in spec if j!=q)
  K=t.row_basis(E)[1]
  for h in H:positive(K,h,cuts.get(j))
  assert len(W[j][1]['r'])<=8
  assert len(L[1])==7
  if witness:
   print(j,11-len(E),len(W[j][1]['r']),L[0],','.join(map(str,map(len,L[1]))),spec.get(j,'-'),sep='\t')
 if not witness:print('PASS',len(spec),'spaces,',len(W),'models, cuts on A-E F-K A-B, all six disk coronas')
 return {j:A[j][0]for j in spec}
def reject(fn):
 try:fn()
 except (AssertionError,ValueError,TypeError,KeyError,IndexError):return
 raise ValueError('invalid control passed')
def controls():
 k=0
 for j,(c,T)in data().items():
  for change in ['p','x','r','n']:
   bad=deepcopy(T)
   if change=='p':bad['p'].pop()
   if change=='x':bad['x'].pop()
   if change=='r':bad['r'][0]=[0,0,0,0]
   if change=='n':bad['n'][0]=-1
   reject(lambda:template(bad,c));k+=1
 for j,(ab,u,v)in split.items():
  K=t.row_basis(relations(spec[j]))[1]
  reject(lambda:positive(K,same(*ab),same(*ab[::-1])));k+=1
 assert k==111;print('PASS',k,'period and sign controls')
if __name__=='__main__':
 models(True)

