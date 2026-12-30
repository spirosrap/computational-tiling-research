"""Exact orthant sections for nonnegative side lengths and ordered increments."""
from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path
import json,sys
import tiles
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parents[1]/'results'
DIRECTIONS=tuple(tiles.U[g]for g in tiles.D)
AXES=tuple(zip(*DIRECTIONS))
def form(h):
 a,b,c=(ord(x)-65 for x in h);assert max(a,b,c)<11 and min(a,b,c)>=0
 return tuple((i==a)-(i==b)-(i==c)for i in range(11))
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
 return all(any(x)for x in C)and all((p[i]==p[j])==(C[i]==C[j])for i,j in combinations(range(11),2))

def wedges(p,order,q,extra=()):
 n=len(order);x=[order.index(a)for a in p]
 # L_i = sum of increments 0..x[i]
 A=[tuple(sum(v for j,v in zip(x,h)if j>=i)for i in range(n))for h in [*AXES,*([form(q)]if q!='free'else[]),*extra]]
 R=tuple(tuple(int(i==j)for i in range(n))for j in range(n))
 for a in A:
  if min(a)>=0 and max(a)or max(a)<=0 and min(a):return ()
  R=clip(R,a)
  if not R or not all(any(y)for y in zip(*R)):return ()
 return tuple(tuple(sum(r[:j+1])for j in x)for r in R)
def rank(A):
 Q=list(A);r=0
 for i in range(11):
  h=next((s for s in Q if s[i]),None)
  if h is None:continue
  r+=1;Q=[tuple(a*h[i]-b*s[i]for a,b in zip(s,h))if s[i]else s for s in Q if s!=h]
 return r

t=tiles
pairs=list(combinations(range(11),2))
def failure(R):
 P=[t.polygon(c)for c in R]
 for i,j in pairs:
  if j-i in (1,10):continue
  d=t.det(t.U[t.D[i]],t.U[t.D[j]])
  if d:
   def crosses(v,c):
    y=t.dif(v[j],v[i])
    a=t.det(y,t.U[t.D[j]])*d
    b=t.det(y,t.U[t.D[i]])*d
    return 0<=a<=c[i]and 0<=b<=c[j]
   if all(crosses(v,c)for v,c in zip(P,R)):return i,j
  else:
   def parallel(v,c):
    y=t.dif(v[j],v[i])
    a,b=t.U[t.D[i]];x=y[0]*a if a else y[1]*b
    if t.det((a,b),y):return False
    return -c[j]<=x<=c[i]if t.D[i]==t.D[j]else 0<=x<=c[i]+c[j]
   if all(parallel(v,c)for v,c in zip(P,R)):return i,j

def key(h,R):
 a,b,c=h;v=tuple(r[a]-r[b]-r[c]for r in R)
 if not any(v):return ()
 if min(v)>=0 or max(v)<=0:return None
 d=gcd(*v);return tuple(x//d for x in v)
