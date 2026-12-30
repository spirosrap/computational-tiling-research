"""Positive axial polygons in the 20-261 directions."""
from collections import Counter,defaultdict
from functools import cache
from fractions import Fraction
from itertools import combinations,product
from math import gcd,lcm
from pathlib import Path
import json,sys
if not __debug__:raise RuntimeError("Enable assertions")
D=(3,2,1,2,3,4,5,4,5,0,1)
U=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
L=(1,2,2,1,1,2,2,1,1,2,1)
def add(p,q):return p[0]+q[0],p[1]+q[1]
def smul(a,p):return a*p[0],a*p[1]
def dif(p,q):return p[0]-q[0],p[1]-q[1]
def det(p,q):return p[0]*q[1]-p[1]*q[0]
def dot(f,x):return sum(a*b for a,b in zip(f,x,strict=True))
def act(M,p):
 a,b,c,d=M
 return a*p[0]+b*p[1],c*p[0]+d*p[1]
def integer(A,n):return isinstance(A,(list,tuple))and len(A)==n and all(type(x)is int for x in A)
def primitive(c):
 m=gcd(*c);assert m>0
 return tuple(x//m for x in c)
def polygon(c):
 v=(0,0);V=[]
 for k,d in zip(c,D,strict=True):
  V.append(v);v=add(v,smul(k,U[d]))
 return V+[v]
def area(P):return sum(det(a,b)for a,b in zip(P,P[1:]))
def simple(c):
 V=polygon(c);assert min(c)>0 and V[-1]==V[0] and area(V)>0
 def opp(a,b,p,q):
  return det(dif(b,a),dif(p,a))*det(dif(b,a),dif(q,a))<=0
 for i,j in combinations(range(11),2):
  if j-i in (1,10):continue
  a,b,p,q=V[i],V[i+1],V[j],V[j+1]
  if any(max(x,y)<min(z,w)or max(z,w)<min(x,y)for x,y,z,w in zip(a,b,p,q)):continue
  assert not(opp(a,b,p,q)and opp(p,q,a,b))
 return True

