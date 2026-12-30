"""Geometric keys for physical one-based line references. No use of published heights in the search."""
from verify import *
import hashlib,re
BASE=Path(__file__).resolve().parent.parent
OUT=BASE/'results'
def unpack(row):
 a,k,n,s,*v=row.split()
 assert a=='P'and set(k)<=set('01234')and 3<=len(k)<=22
 n=int(n);assert 1<=n<=20 and len(v)==2*n
 v=list(map(int,v))
 P=[]
 for x,y in zip(v[::2],v[1::2]):
  assert x%3==y%3!=0
  P.append((x//3,y//3,x%3-1))
 return 'P_'+k,body(P)
def trace(P):
 # CCW unit boundary via the uncancelled sides of CCW triangle lists.
 edges=set()
 for x,y,t in P:
  a,b,c=(x+t,y+t),(x+1,y),(x,y+1)
  if t:b,c=c,b
  for e in ((a,b),(b,c),(c,a)):
   if e[::-1]in edges:edges.remove(e[::-1])
   else:edges.add(e)
 nxt=dict(edges);assert len(nxt)==len(edges)
 v=min(nxt);p=v;ds=[]
 while True:
  q=nxt.pop(p);ds.append(VECT.index((q[0]-p[0],q[1]-p[1])));p=q
  if p==v:break
 assert not nxt
 w=''.join(str((d-ds[i-1]+2)%6)for i,d in enumerate(ds))
 assert set(w)<=set('01234') and sum(int(c)-2 for c in w)==6
 return 'P_'+min(u[i:]+u[:i] for u in (w,w[::-1]) for i,c in enumerate(u) if c==max(w))
def to_frame(P,Q):
 for m in M:
  S=image(m+(0,0),P)
  a,b,_=min(S);x,y,_=min(Q)
  g=m+(x-a,y-b)
  if image(g,P)==Q:return g
 raise ValueError('noncongruent shapes')
def published(pairs):
 x=list(map(int,pairs.split()))
 assert x and len(x)%2==0
 T=[]
 for a,b in zip(x[::2],x[1::2]):
  assert a%3==b%3 and a%3 in (0,1)
  T.append((a//3,b//3,a%3))
 return body(T)
def fetch_local(src):
 # Check an existing personal copy if requested. This script does no network I/O.
 files={};observed={}
 for n in [7,*range(9,21)]:
  name=f"{n:02d}iamond_{0 if n<=12 else 2}up.txt"
  blob=(Path(src)/name).read_bytes()
  lines=blob.decode().splitlines();assert len(lines)%2==0
  files[name]=[len(lines),hashlib.sha256(blob).hexdigest()]
  for i in range(0,len(lines),2):
   a,b=map(int,re.fullmatch(r'\s*Hc = (\d+) Hh = (\d+)\s*',lines[i+1]).groups())
   if b<3 and a<3:continue
   P=published(lines[i]);assert len(P)==n
   key=trace(P);assert key not in observed
   observed[key]=[f'{n}-{i+1}',a,b,' '.join(lines[i].split())]
 return dict(base='https://cs.uwaterloo.ca/~csk/heesch/iamond/',files=files,records=observed)
def read_catalog():
 C=read(OUT/'catalog.json')
 used=set()
 for k,(tag,hc,hh,row)in C['records'].items():
  n,line=map(int,tag.split('-'))
  name=f"{n:02d}iamond_{0 if n<=12 else 2}up.txt"
  assert line%2 and 1<=line<C['files'][name][0]and (name,line)not in used
  used.add((name,line))
  P=published(row);assert len(P)==n and trace(P)==k
  assert 0<=hc<=hh and hh>=3
 return C['records']
if __name__=='__main__':
 assert len(sys.argv)==2
 assert fetch_local(sys.argv[1])==read(OUT/'catalog.json')
 print('PASS all published source comparisons')
