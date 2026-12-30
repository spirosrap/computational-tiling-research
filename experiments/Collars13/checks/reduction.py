"""Verify all proposed equation branches from first principles.
A split requires a failed local test under the assumption that no listed
equality holds. Every equality is also pursued in the entire subspace."""
from pathlib import Path
from functools import cache
from itertools import combinations
from collections import Counter
import algebra as a, ports, tiles as t
import json,sys
if not __debug__:raise RuntimeError('Enable assertions')
def determinant(M):
 if not M:return 1
 return sum((-1)**i*h*determinant([r[:i]+r[i+1:]for r in M[1:]])for i,h in enumerate(M[0])if h)
@cache
def extremal(K):
 # Positive cone in the linear kernel. Take all possible sets of d-1
 # active length constraints and both signs of the cofactor vector.
 d=len(K);assert 1<=d<=5
 cols=tuple(zip(*K,strict=True));R=set()
 for J in combinations(sorted(set(cols)),d-1):
  u=tuple((-1)**i*determinant([v[:i]+v[i+1:]for v in J])for i in range(d))
  if not any(u):continue
  h=tuple(t.dot(col,u)for col in cols)
  if max(h)<=0:h=tuple(-x for x in h)
  if min(h)>=0:R.add(t.primitive(h))
 if len(R)<d or any(not any(q)for q in zip(*R,strict=True)):return ()
 return tuple(sorted(R))
def code(s):
 g=a.labels(s);assert len(g)==3
 return g
def expression(q,r):
 i,j,k=q;return r[i]-r[j]-r[k]
def restriction(q,K):
 v=tuple(expression(q,r) for r in K)
 if not any(v):return None
 u=t.primitive(v)
 return max(u,tuple(-x for x in u))
def crosses(q,R):
 w=[expression(q,r)for r in R]
 return min(w)<0<max(w)
class Domain:
 def __init__(self,p,e,E,K,R,cuts):
  self.p=p;self.K=K;self.R=R;self.cuts=set()
  for q in cuts:
   assert crosses(q,R)
   row=restriction(q,K)
   assert row and row not in self.cuts
   self.cuts.add(row)
 def compare(self,i,j,d):
  if d is None:return True
  if not d:return self.p[i]==self.p[j]
  return self.p[i]!=self.p[j]and any(d*(x[i]-x[j])>0 for x in self.R)
 def possible(self,q):
  row=restriction(q,self.K)
  return row is None or row not in self.cuts and crosses(q,self.R)
def analyze(objects,U):
 # Run all domains in parallel with Python integer masks.
 # A bit in mixed means that some possible continuation to a flat
 # endpoint remains on this particular ray.
 full=(1<<len(objects))-1
 @cache
 def allow(i,j,d):
  if d is None:return full
  return sum(1<<k for k,g in enumerate(objects)if g.compare(i,j,d))
 @cache
 def feasible(q):
  return sum(1<<k for k,g in enumerate(objects)if g.possible(q))
 live={p:full for p in U};mixed=live.copy()
 iterations=0
 while True:
  iterations+=1;fresh={};changed=False
  for p,A in U.items():
   survivors=[];good=other=0
   for d,m,req,cond in A:
    value=allow(p[1]//4,p[3]//4,d)
    for h in req:
     value&=live[h]
     if not value:break
    if value and cond:
     q,terms=cond
     permitted=feasible(q)
     for h in terms:permitted|=mixed[h]
     value&=permitted
    if value:
     survivors.append((d,m,req,cond))
     good|=value
     if m:other|=value
   assert not (good&~live[p]or other&~mixed[p])
   if (good,other)!=(live[p],mixed[p]):changed=True
   live[p]=good;mixed[p]=other
   if good:fresh[p]=survivors
  U=fresh
  if not changed:break
 result=full
 for i in range(13):result&=live[ports.terminal(3,i)]
 return result,iterations
def read_tree(rows,tree):
 assert type(tree)is list and len(rows)==len(tree)
 assert sorted(rows)==[f'{p} {w} {n}'for p,w,n,_ in tree]and len(set(rows))==len(rows)
 C=a.checked()
 # Solving from the raw equalities afresh also checks the C++ dimension.
 tests=[];geometry=[];stats=Counter()
 for p,choice,n,certificate in tree:
  assert type(n)is int and len(p)==13
  def visit(more,item,dim):
   e=a.equality(p)
   E,L=a.basis(e,more);K=tuple(L)
   assert len(K)==dim
   ok=K and a.fits(K,e)
   R=extremal(K)if ok else ()
   if item=='linear':
    assert not R;stats['infeasible']+=1;return
   assert R
   if item=='seed':
    assert len(K)==1 and a.scaleq(K[0],t.L);stats[item]+=1;return
   if isinstance(item,str)and item.startswith('T'):
    j=int(item[1:]);assert item=='T'+str(j)and a.contains(C[j][0],K)
    stats['positive']+=1;return
   if isinstance(item,list)and item[0]=='geometry':
    assert len(item)==2 and 1<=dim<=2 and [list(v)for v in R]==item[1]
    geometry.append((p,R));stats['geometry '+str(dim)]+=1;return
   if item=='blocked':cuts=();stats[item]+=1
   else:
    assert isinstance(item,list)and item[0]=='branch'and len(item)>1
    cuts=[code(q) for q,x in item[1:]];stats['branch']+=1
   tests.append(Domain(p,e,E,K,R,cuts))
   for j,q in enumerate(cuts):
    visit(more+(q,),item[1+j][1],dim-1)
  visit(()if choice=='free'else (code(choice),),certificate,n)
 print('Tree totals',dict(stats),flush=True)
 return tests,geometry
def checked():
 rows=(a.root/'residual.txt').read_text().splitlines()
 tree=a.load('proofs.json')
 assert len(rows)==1069
 return read_tree(rows,tree)
def main():
 tests,Z=checked()
 assert len(Z)==16 and len(tests)==969
 R,n=analyze(tests,ports.rules(3))
 assert R==0
 print('PASS',len(tests),'local contradictions with cone restrictions in',n,'passes')
if __name__=='__main__':main()
