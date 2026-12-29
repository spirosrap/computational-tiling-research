"""Recover the exact cohort from the preserved raw two-line files."""
from data import *
import gzip
TAGS=['15-93','17-125','20-205','20-273','22-33','24-129']
def files():
 A={};stats={}
 for n in [7,*range(9,25)]:
  f=BASE/'source'/f'{n:02d}iamond_{0 if n<=12 else 2}up.txt'
  L=f.read_text().splitlines();assert L and not len(L)%2
  j=0
  for i in range(0,len(L),2):
   assert re.fullmatch(r'Hc = [0-9]+ Hh = [0-9]+',L[i+1].strip())
   if L[i+1].strip()=='Hc = 1 Hh = 2':
    tag=f'{n}-{i+1}'
    P=published(L[i])
    assert len(P)==n
    A[tag]=L[i];j+=1
  stats[n]=[len(L)//2,j,sum(int(t.split('-')[0])==n for t in TAGS)]
 return A,stats
def cohort(data,A):
 seen=set()
 def consume(tag,text,key):
  assert key not in seen and key==trace(published(text))
  assert text==A.pop(tag)
  seen.add(key)
 for tag in TAGS:
  d=read(BASE/'six/results'/(tag+'.json'))
  assert tag==d['id']and d['source'][1]=='Hc = 1 Hh = 2'
  consume(tag,d['source'][0],d['word'])
 for r in data:
  key,P=unpack(r['row'])
  assert image(pose(r['public']),P)==published(r['raw'])
  consume(r['tag'],r['raw'],key)
 assert not A and len(seen)==985
if __name__=='__main__':
 A,S=files()
 data=json.load(gzip.open(OUT/'resolved.gz'))
 cohort(data,A)
 assert {str(n):v for n,v in S.items()}==read(OUT/'counts.json')
 print('PASS exact catalogue cohort. Values are all rows, 1/2 selected, strict gains')
 for n,u in S.items():print(n,*u)
