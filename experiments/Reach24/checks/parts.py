"""Verify contiguous production slices and their exact counters at order 24."""
from pathlib import Path
from hashlib import sha256
import json,sys
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parent.parent/'results'
def total(kind,rows):
 lengths={'all':[8,4,6,6,6,14,11],'grid':[6,8,8,8]}[kind]
 answer=[]
 for j,group in enumerate(zip(*rows,strict=True)):
  fields=[]
  for k,col in enumerate(zip(*[s.split()for s in group],strict=True)):
   if kind=='all':
    number=(j==0 and k==3)or (1<=j<=5 and k>0)or(j==6 and k in (1,3,5,7,10))
    top=j==4
   else:
    number=(j==0 and k in (3,5))or(j>=1 and k in (3,5,7))
    top=j>0 and k==7
   if number:
    assert all(v.isdecimal()for v in col)
    fields.append(str((max if top else sum)(map(int,col))))
   else:
    assert len(set(col))==1
    fields.append(col[0])
  assert len(fields)==lengths[j]
  answer.append(' '.join(fields))
 assert len(answer)==len(lengths)
 return '\n'.join(answer)+'\n'
def counters(h,g,a,n):
 assert h[0]==f'order 24 simple {n} mode all skipped 0'
 v=[list(map(int,x.split()[1:]))for x in h[1:-1]]
 assert sum(v[0])==n
 c=sum(v[1]);r=int(h[6].split()[1]);p=int(h[6].split()[3])
 assert c+r+p==v[0][0] and sum(v[-1])==p
 if g:
  assert g[0]==f'order 24 cases {c} unresolved 0'
  assert sum(int(x.split()[3])for x in g[1:])==c
 return c,r,p
def digest(f,n):
 q=sha256()
 while n:
  buf=f.read(min(n,4<<20));assert buf
  q.update(buf);n-=len(buf)
 return q.hexdigest()
def check(work=None):
 folder=base/'parts'
 records=json.loads((folder/'segments.json').read_text())
 assert len(records)>1
 prev=0;allrows=[];grids=[];seen=set()
 for tag,parts in records:
  f=folder/('24'+tag)
  a,n,labels=json.loads(f.with_suffix('.range').read_text())
  assert a==prev and n>0 and labels and not set(labels)&seen and len(labels)==len(set(labels))
  seen.update(labels);prev=a+n
  h=f.with_suffix('.all').read_text().splitlines()[-7:]
  g=f.with_suffix('.grid').read_text().splitlines()[-4:]
  c,r,p=counters(h,g,a,n)
  assert parts['negative'][0]==8*c and parts['high'][0]==8*r and parts['direct'][0]==8*n
  allrows.append(h);grids.append(g)
 assert (base/'24.all').read_text()==total('all',allrows)
 assert (base/'24.grid').read_text()==total('grid',grids)
 assert int((base/'d24.log').read_text().splitlines()[-1].split()[1])==prev
 suffixes={'per','ext','high','checked','negative','direct'}
 assert all(set(v)==suffixes for _,v in records)
 for ext in sorted(suffixes):
  if ext in ('direct','negative'):
   if work is None:continue
   f=work/('d24.bin'if ext=='direct'else '24.negative')
  else:f=base/('24.'+ext)
  with f.open('rb')as src:
   for _,v in records:
    n,h=v[ext];assert digest(src,n)==h
   assert not src.read(1)
 print('PASS contiguous production segments',len(records),prev,'with regenerated streams' if work else 'using saved audit totals')
if __name__=='__main__':
 check(Path(sys.argv[1])if len(sys.argv)>1 else None)

