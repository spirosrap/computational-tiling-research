"""Second arithmetic proof for the finite continuation tree. Start with a
nonnegative orthant on the distinct classes, intersect it one row at a time,
and propagate sets of rejected instances on full circular words."""
from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path
import json,sys
import circles
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parents[1]/'results'
DIRECTIONS=((1,-1),(1,0),(1,-1),(1,0),(0,1),(-1,0),(-1,1),(0,1),(-1,1),(-1,0),(0,-1),(-1,0),(0,-1))
AXES=tuple(zip(*DIRECTIONS))
def form(h):
 a,b,c=(ord(x)-65 for x in h);assert max(a,b,c)<13 and min(a,b,c)>=0
 return tuple((i==a)-(i==b)-(i==c)for i in range(13))
def dot(r,x):return sum(a*b for a,b in zip(r,x,strict=True))
def reduced(v):
 n=gcd(*v)
 if n==0:return ()
 return tuple(a//n for a in v)
@cache
def clip(R,h):
 V=[(dot(r,h),r)for r in R]
 # Intersect all chords across the separating plane. Redundant answers
 # can only have a larger support than a surviving primitive ray.
 C={x for a,x in V if not a}
 for a,x in V:
  if a<=0:continue
  for b,y in V:
   if b<0:C.add(reduced(tuple(a*j-b*i for i,j in zip(x,y))))
 pieces=sorted((sum(1<<i for i,a in enumerate(x)if a),x)for x in C)
 good={}
 for mask,v in pieces:
  assert min(v)>=0 and mask and dot(v,h)==0
  if any((e&mask)==e for e in good):continue
  good[mask]=v
 return tuple(sorted(good.values()))
def starting(p,choice):
 R=tuple(tuple(int(q==c)for q in p)for c in sorted(set(p)))
 for h in AXES:R=clip(R,h)
 return R if choice=='free'else clip(R,form(choice))
def usable(p,R):
 if not R:return False
 C=list(zip(*R,strict=True))
 return all(any(x)for x in C)and all((p[i]==p[j])==(C[i]==C[j])for i,j in combinations(range(13),2))
def satisfies(line,R):
 _,groups,additional,_,_,_=line.split('\t')
 for x in R:
  for g in groups.split():
   if len({x[ord(k)-65]for k in g})!=1:return False
  if ' 'in additional:
   if tuple(map(int,additional.split()))!=x:return False
  elif additional!='-'and dot(form(additional),x):return False
 return True
def normalized(v):
 got=reduced(v)
 return max(got,tuple(-z for z in got))
def cases(rows,T):
 models=(base/'table.tsv').read_text().splitlines()[1:];assert len(models)==33
 assert rows==[f'{x} {y} {z}'for x,y,z,_ in T]
 Q=[];ends=[];used=Counter()
 for p,choice,n,obj in T:
  def visit(R,z):
   if not usable(p,R):
    assert z=='linear';used[z]+=1;return
   if z=='seed':
    assert R==((1,1,1,2,1,1,1,1,1,1,1,1,1),);used[z]+=1;return
   if isinstance(z,str)and z.startswith('T'):
    assert satisfies(models[int(z[1:])-1],R);used['models']+=1;return
   if z=='blocked':
    Q.append((R,set()));used[z]+=1;return
   assert type(z)is list
   if z[0]=='geometry':
    assert R==tuple(map(tuple,z[1]));ends.append((p,R));used[z[0]]+=1;return
   assert z[0]=='branch'and len(z)>1
   cuts=set();used[z[0]]+=1
   for name,child in z[1:]:
    h=form(name);vals=tuple(dot(h,r)for r in R)
    assert min(vals)<0<max(vals)
    key=normalized(vals);assert key not in cuts;cuts.add(key)
    visit(clip(R,h),child)
   Q.append((R,cuts))
  visit(starting(p,choice),obj)
 print('PASS independent cone sections',dict(used),flush=True)
 return Q,ends
def reject(Q,words):
 # A bit marks a failure. The two tables record a missing ray and a
 # missing continuation to another flat end. Use simultaneous rounds.
 allbits=(1<<len(Q))-1
 @cache
 def compare(i,j,d):
  if d is None:return 0
  if d<0:return compare(j,i,1)
  m=0
  for a,(R,C)in enumerate(Q):
   if d==0:bad=any(x[i]!=x[j]for x in R)
   else:bad=all(x[i]<=x[j]for x in R)
   if bad:m|=1<<a
  return m
 @cache
 def ruled_out(i,j,k):
  m=0
  for a,(R,C)in enumerate(Q):
   v=tuple(x[i]-x[j]-x[k]for x in R)
   if any(v)and (min(v)>=0 or max(v)<=0 or normalized(v)in C):m|=1<<a
  return m
 matrix=[]
 ids={p:i for i,p in enumerate(words)}
 for (k,x,h,y),terms in words.items():
  line=[]
  for d,m,l,z in terms:
   r=compare(x//4,y//4,d)
   if r==allbits:continue
   if z:
    a=ruled_out(*z[0]);b=[ids[q]for q in z[1]]
   else:a=0;b=[]
   line.append((r,m,tuple(ids[q]for q in l),a,b))
  matrix.append(line)
 lost=[0]*len(words);nochange=lost[:];rounds=0
 while True:
  rounds+=1
  A=[];B=[]
  for n,line in enumerate(matrix):
   fail=allbits;nomix=allbits
   if lost[n]!=allbits:
    for blocked,m,req,condition,others in line:
     bad=condition
     for q in others:bad&=nochange[q]
     bad|=blocked
     for q in req:bad|=lost[q]
     fail&=bad
     if m:nomix&=bad
     if not nomix:break
   A.append(fail);B.append(nomix)
  if A==lost and B==nochange:break
  lost,nochange=A,B
 excluded=0
 for n in range(13):excluded|=lost[ids[3,4*n,3,99]]
 assert excluded==allbits
 print('PASS secondary rejection of all',len(Q),'domains,',rounds,'synchronous rounds')
if __name__=='__main__':
 Q,Z=cases((base/'residual.txt').read_text().splitlines(),json.loads((base/'proofs.json').read_text()))
 assert len(Q)==969 and len(Z)==16
 reject(Q,circles.simplify(circles.records()))
