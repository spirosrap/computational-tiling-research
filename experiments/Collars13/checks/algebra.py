"""Test the full permutation-free lengths theorem with integer and rational arithmetic."""
from tiles import integer
from functools import lru_cache
import tiles as t
from pathlib import Path
from itertools import combinations
from collections import Counter
import gzip,json,sys
if not __debug__:raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parents[1]/'results'
def load(n):
 p=root/n
 if p.suffix=='.gz':
  with gzip.open(p,'rt')as h:return json.load(h)
 return json.loads(p.read_text())
def basis(e,extra=()):
 C=[tuple(t.U[d][k]for d in t.D)for k in (0,1)]
 C.extend(tuple(int(x==i)-sum(x==u for u in J)for x in range(13))for i,*J in tuple(e)+tuple(extra))
 return t.row_basis(C)
def fits(K,e):
 cols=list(zip(*K,strict=True))
 return all(any(c)for c in cols)and all((cols[i]==cols[j])==((i,j)in e)for i,j in combinations(range(13),2))
def canon(z):return tuple(tuple(t)if isinstance(t,list)else t for t in z)
def labels(s):
 assert type(s)is str and all('A'<=x<='M'for x in s)
 return tuple(ord(x)-65 for x in s)
def equality(C):return tuple((i,j)for i,j in combinations(range(13),2)if C[i]==C[j])
def size(e):
 return 13-len({j for i,j in e})
def named(e):return ','.join(chr(65+i)+chr(65+j)for i,j in e)or 'free'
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
def pin():
 r=load('identity.json');z=r['source_frame']
 assert z['id']=='20-15'and z['line']==15 and z['Hc']==z['Hh']==3
 C={(3*x+1+h,3*y+1+h)for x,y,h in z['shape']}
 assert C=={(u-6,v+3)for u,v in poly(t.L)}
 A=list(map(int,r['source_pairs'].split()));assert len(A)==40
 assert C=={(u+1,v+1)for u,v in zip(A[::2],A[1::2])}
 return C
def torus(T,C):
 assert integer(C,13)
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

def letters(g):return ''.join(chr(65+i)for i in g)
def relations(name):
 groups=[labels(s)for s in name.split()]
 flat=[i for g in groups for i in g]
 assert len(set(flat))==len(flat)and all(len(g)>=2 and tuple(sorted(g))==g for g in groups)
 return tuple(sorted(pair for g in groups for pair in combinations(g,2)))
def contains(E,K):return all(t.dot(f,z)==0 for f in E for z in K)
def ratio_space(c):
 return t.row_basis([tuple(c[0]*int(i==j)-c[j]*int(i==0)for i in range(13))for j in range(1,13)])
def subtract(i,j):return tuple(int(k==i)-int(k==j)for k in range(13))
def scaleq(X,Y):return all(a*Y[0]==b*X[0]for a,b in zip(X,Y,strict=True))
def in_model(C,a):
 h=a['condition']
 if h=='ratio':return scaleq(C,a['example'])
 if any(C[i]!=C[j]for i,j in relations(a['require'])):return False
 if h=='-':return True
 if '>'in h:
  i,j=labels(h[::2]);return C[i]>C[j]
 i,j,k=labels(h);return C[i]==C[j]+C[k]
def rule(a):
 assert set(a)=={'require','condition','example','balls','model'}
 cond=a['condition'];C=a['example'];T=a['model']
 assert integer(C,13)and min(C)>0 and t.primitive(C)==tuple(C)
 e=relations(a['require'])
 assert e==equality(C) and in_model(C,a)
 sign=();additional=()
 if cond=='ratio':E,K=ratio_space(C)
 else:
  if '>'in cond:
   assert len(cond)==3 and cond[1]=='>'
   sign=labels(cond[::2])
  elif cond!='-':
   assert len(cond)==3
   additional=(labels(cond),)
  E,K=basis(e,additional)
 assert fits(K,e)and contains(E,[C])
 F,G,(j,R,counts,degree)=t.check(T)
 assert E==F and len(K)==13-len(E)
 # Reduce every atom to a positive side, the indicated difference,
 # or (for the isolated rays) a number with the sign at the example.
 allowed=set(zip(*K,strict=True))
 if sign:
  i,k=sign;allowed.add(tuple(v[i]-v[k]for v in K))
 if len(K)>1:assert all(tuple(t.dot(f,v)for v in K)in allowed for f in G)
 assert 1<=len(T['r'])<=8 and len(R)==7
 assert [list(map(list,L))for L in R]==a['balls']
 assert R[0]==[(0,0,0)] and j==0
 A,B,h=t.values(T,C)
 assert not any(A)and min(B)>0 and not h
 return E,K,e,additional,sign,torus(T,C)
# Use these whole equation spaces to test membership. Additional gluing
# templates at ties or with the opposite sign are checked below.
ROWS_OF_MODELS=tuple([*range(1,19),19,21,23,25,28,29,30,31,32,34,35,37,39,40,41])
@lru_cache(None)
def checked():
 return verify(load('models.json'))
def verify(M):
 assert len(M)==41
 R={i:rule(a)for i,a in enumerate(M,1)}
 classes={}
 for z,(p,q)in enumerate(zip(ROWS_OF_MODELS,range(1,34),strict=True)):
  E,K,e,extra,sign,m=R[p]
  if sign:
   G,_,_,_,s,_=R[p+1];assert G==E and s==sign[::-1]
   H,_=t.row_basis((*E,subtract(*sign)))
   k=27 if p in (19,21,35,37)else 33
   assert contains(R[k][0],t.row_basis(H)[1])
  classes[q]=(E,K,e,extra,p)
 assert len(classes)==33
 for q,(E,K,e,extra,p)in classes.items():
  C=M[p-1]['example']
  assert [l for l,(F,*_)in classes.items()if contains(F,[C])]==[q]
 assert all(any(contains(E,t.row_basis(F)[1])for E,*_ in classes.values())for F,*_ in R.values())
 assert Counter(len(K)for _,K,*_ in classes.values())=={7:9,6:15,5:3,3:1,2:2,1:3}
 assert len(pin())==20
 return classes
def matrix_table(C):
 return '\n'.join(''.join(letters(h)for h in e)+' '+(letters(add[0])if add else'-')
    for E,K,e,add,i in C.values()if len(K)>1)+'\n'
def classify(L,C):
 return [j for j,(E,*_)in C.items()if contains(E,[L])]
def catalogue(M,classes):
 A=['subspace\tequal groups\tcondition\tdimension\tmodels including ties\tunique example']
 for j,(E,K,e,add,i)in classes.items():
  a=M[i-1];names=[i]
  if '>'in a['condition']:names+=[i+1,27 if i in (19,21,35,37)else 33]
  c=' '.join(map(str,a['example']))
  s=c if a['condition']=='ratio'else ('-'if not add else letters(add[0]))
  A.append('\t'.join([str(j),a['require'],s,str(len(K)),','.join(map(str,names)),c]))
 return '\n'.join(A)+'\n'
if __name__=='__main__':
 C=checked();M=load('models.json')
 print('PASS 33 irredundant spaces and 41 model checks including signs and ties')
 print('Examples, centroid coverage, exact six layers, group sizes',Counter(len(t['model']['r'])for t in M))
 print('Dimensions',Counter(len(k)for E,k,*_ in C.values()))
 assert catalogue(M,C)==(root/'table.tsv').read_text()
