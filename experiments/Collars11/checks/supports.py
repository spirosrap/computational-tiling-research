import sys,json
from pathlib import Path
from collections import Counter
from functools import cache
import ports
from algebra import key
import tiles as t
B=Path('build')
def letters(g):return ''.join(chr(i+65)for i in g)
def group(jobs,X=None):
 k=3
 U=ports.rules(k)
 full=(1<<len(jobs))-1
 @cache
 def allow(i,j,d):
  if d is None:return full
  if not d:return sum(1<<u for u,(p,R)in enumerate(jobs)if p[i]==p[j])
  if d<0:return allow(j,i,1)
  return sum(1<<u for u,(p,R)in enumerate(jobs)if any(r[i]>r[j]for r in R))
 @cache
 def feasible(q):
  i,j,h=q;f=0
  for u,(p,R)in enumerate(jobs):
   z=key(q,R)
   if z is not None and (not z or X is None or z not in X[u]):f|=1<<u
  return f
 @cache
 def permitted(p,z):return allow(p[1]//4,p[3]//4,z)
 live={p:full for p in U};mixed=live.copy()
 steps=0
 def evaluate(act,p):
  d,m,T,Q=act
  val=permitted(p,d)
  for n in T:
   val&=live[n]
   if not val:return 0
  if val and Q:
   q,w=Q
   z=feasible(q)
   for n in w:z|=mixed[n]
   val&=z
  return val
 while True:
  step=False;Y={};steps+=1
  for p,L in U.items():
   new=[];a=b=0
   for act in L:
    g=evaluate(act,p)
    if not g:continue
    a|=g
    if act[1]:b|=g
    new.append(act)
   if new:Y[p]=new
   if live[p]!=a or mixed[p]!=b:step=True;live[p]=a;mixed[p]=b
  U=Y
  if not step:break
 h=full
 for i in ports.SIDES:h&=live[ports.terminal(k,i)]
 if X is not None:
  assert len(X)==len(jobs) and not h
  return
 options=[set()for _ in jobs]
 for z in U.get(ports.terminal(k,0),[]):
  q=z[-1];m=evaluate(z,ports.terminal(k,0))&h
  extra=0
  if q:
   for y in q[1]:extra|=mixed[y]
  else:extra=full
  while m:
   u=(m&-m).bit_length()-1
   options[u].add('free'if extra>>u&1 else letters(q[0]))
   m&=m-1
 assert sum(map(bool,options))==h.bit_count()
 return [(p,R,sorted(t)if 'free'not in t else ['free'])for (p,R),t in zip(jobs,options)if t]
