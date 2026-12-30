"""Local ray continuations at guaranteed contact depths.
The symbolic implications retain every actual continuation. Neither
existence of a solution to these implications nor any counts prove a tiling."""
import sys, itertools, functools
from pathlib import Path
import tiles as t
if not __debug__:raise RuntimeError("Enable assertions")
D=t.D
ANGLE=tuple((D[i-1]+3-D[i])%6 for i in range(11))
assert ANGLE==(1,4,4,2,2,2,2,4,2,2,2)
CODES=range(44)
SIDES=range(11)

# A ray points forward or backward on an owner's native side, from
# a vertex or from its relative interior. The code is 4i+2*flat+backward.
def angle(x):
 return 3 if x&2 else ANGLE[(x//4+(x&1))%11]
def other(x):
 if x&2:return x^1
 return (x+3 if x&1 else x-3)%44
assert all(other(other(i))==i and angle(other(i))==angle(i)for i in CODES)
def pair(k,x,h,y):
 # The labels are lower bounds on depth in the same packing.
 assert k>=0 and h>=0 and abs(k-h)<=1
 if k<h or (k==h and x>y):return h,y,k,x
 return k,x,h,y
@functools.cache
def gaps(q):
 if q<0:return ()
 if q==0:return ((),)
 return tuple((x,)+t for x in CODES for t in gaps(q-angle(x)))
def chain(k,x,h,y,extra):
 # From the second ray of one original wedge to the second ray
 # of the other. Extra wedges get guaranteed depth k-1.
 t=other(x);r=k;R=[]
 for a in extra:
  R.append(pair(r,t,k-1,a));t=other(a);r=k-1
 R.append(pair(r,t,h,other(y)))
 return tuple(R)
def knot(req,far=None):
 # If present the two sides opposing an internal mark yield a
 # length sum, unless one of the two arcs can have another flat end.
 parts=[];need=[];lines=[]
 if far is not None:
  u,v,a,b=far
  if (a|b)&2:
   if (u|v)&2:return None
   parts.append((b if a&2 else a)//4)
   lines.append((a if a&2 else b)//4)
 for p in req:
  _,x,_,y=p
  if (x|y)&2:
   assert not (x&y&2)
   parts.append((y if x&2 else x)//4)
   lines.append((x if x&2 else y)//4)
   need.append(p)
 if not parts:return None
 assert len(parts)==2 and lines[0]==lines[1]
 return (lines[0],*sorted(parts)),tuple(need)
def moves(p):
 k,u,h,v=p
 if (u&v&2)or angle(u)+angle(v)>6:return
 for m,n in ((0,0),(0,2),(2,0)):
  a=((u&~2)^1)|m;b=((v&~2)^1)|n
  vacancy=6-angle(a)-angle(b)
  if vacancy<0:continue
  left=bool((u|a)&2);right=bool((v|b)&2)
  cmp=None if left and right else int(left)-int(right)
  # A complete side is strictly shorter than a proper supersegment.
  if cmp and u//4==v//4:continue
  mixed=bool(m|n)
  if k==0:
   yield cmp,mixed,(),None
   continue
  for w in gaps(vacancy):
   req=chain(k,a,h,b,w)
   yield cmp,mixed,req,knot(req,(u,v,a,b))
def roots(V,k,i):
 x=4*i
 for w in gaps(6-angle(x)):
  req=chain(k,other(x),k, x,w)
  if all(p in V for p in req):
   yield None,False,req,knot(req)
def coarse(M,allow):
 # Test the bare implications. Success simply retains a possibility.
 U={}
 for p,A in M.items():
  Y=[v for v in A if allow(p[1]//4,p[3]//4,v[0])]
  if Y:U[p]=Y
 while True:
  V={}
  for p,A in U.items():
   Y=[v for v in A if all(x in U for x in v[2])]
   if Y:V[p]=Y
  if len(U)==len(V):return V
  U=V
def whole(V,k):return all(any(roots(V,k,i))for i in SIDES)
@functools.cache
def raw(k):
 V={}
 for r in range(k+1):
  for h in range(max(0,r-1),r+1):
   for x,y in itertools.product(CODES,repeat=2):
    if r==h and x>y:continue
    p=r,x,h,y;A=list(moves(p))
    if A:V[p]=A
 return V
def terminal(k,i):return k,4*i,k,99
@functools.cache
def rules(k):
 V=coarse(raw(k),lambda *_:True)
 assert whole(V,k)
 U=dict(V)
 for i in SIDES:U[terminal(k,i)]=list(roots(V,k,i))
 return U
