"""Generate every parameter case, with independently derived direction and sign bounds."""
from verify import *
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import sys,gzip
base=(1,1,1,2,1,1,1,1,1,1,1,1,1)
directions=(5,0,5,0,1,3,2,1,2,3,4,3,4)
def weight(x):return {'+':1,'-':-1,'.':0}[x]
def sides(w,q):
 return [k*q.denominator+weight(c)*q.numerator for k,c in zip(base,w,strict=True)]
def corners(lengths):
 v=[];a=b=0
 for n,d in zip(lengths,directions,strict=True):
  v.append((a,b));x,y=VECT[d];a+=n*x;b+=n*y
 assert (a,b)==(0,0);return v
def spread(V):
 return max(max(A)-min(A)for A in [[x for x,y in V],[y for x,y in V],[x+y for x,y in V]])
def allwords():
 z=[]
 for d in (2,3):
  for J in combinations(range(len(base)),d):
   if d==3 and any((directions[i]-directions[j])%3==0 for i,j in combinations(J,2)):continue
   for H in product('+-',repeat=d-1):
    w=['.']*len(base)
    for i,c in zip(J,('+',)+H,strict=True):w[i]=c
    p,q=map(sum,zip(*[(weight(t)*VECT[v][0],weight(t)*VECT[v][1])for t,v in zip(w,directions)]))
    if (p,q)!=(0,0):continue
    assert spread(corners(list(map(weight,w))))==1
    z.append(''.join(w))
 assert len(z)==len(set(z))==102
 assert Counter(13-w.count('.')for w in z)=={2:22,3:80}
 assert spread(corners(base))==5
 return z
def domain(w):
 return max(-v for v,t in zip(base,w)if t=='+'),min((v for v,t in zip(base,w)if t=='-'),default=None)
def cases(w):
 lo,hi=domain(w);assert lo==-1 and hi in (1,2,None)
 # Start from the entire signed integer coefficient box, reduce fractions.
 T=sorted({F(a,b)for a in range(-35,36)for b in range(1,8)if lo*b<a and(hi is None or a<hi*b)})
 last=F(lo)
 for x in T+[None if hi is None else F(hi)]:
  q=last+1 if x is None else F(last.numerator+x.numerator,last.denominator+x.denominator)
  assert last<q and (x is None or q<x)
  yield last,x,q
  if x is not None and x!=hi:yield x,x,x
  last=x
def ticket(w,q):return f'{w} {q.numerator} {q.denominator}'
def design():
 for w in allwords():
  for a,b,q in cases(w):
   assert min(sides(w,q))>0
   yield w,a,b,q
def construct(w,q):
 lengths=sides(w,q);assert min(lengths)>0
 # Trace unit edges and flood from the face on the left of the first edge.
 walls=set();seen=set();a=b=0
 for d,n in zip(directions,lengths):
  x,y=VECT[d]
  for i in range(n):
   p=(a,b);assert p not in seen;seen.add(p);a+=x;b+=y
   walls.add(frozenset((p,(a,b))))
 assert (a,b)==(0,0)
 v=corners(lengths)
 size=sum(x*b-y*a for (x,y),(a,b)in zip(v,v[1:]+v[:1]))
 assert size>0
 Q=[(0,-1,1)];P=set(Q)
 for t in Q:
  for u in edge(t):
   if u not in P and vertices(t)&vertices(u)not in walls:
    P.add(u);Q.append(u)
  assert len(P)<=size
 assert len(P)==size
 disk(P);return frozenset(P)
def parse(line,w,q):
 a=line.strip().split();assert a[:3]==ticket(w,q).split()
 if a[3:]==['non']:return ('non',),0
 raw=int(a[3]);status=[];nodes=0
 for token in a[4:]:
  code,count=token.split('.');assert code in ('0','1')and int(count)>0
  status.append(int(code));nodes+=int(count)
 assert status in [[0],[1,0],[1,1,0],[1,1,1]]
 return (raw,*status),nodes
def label(k):
 if k==('non',):return 'invalid'
 if k[-1]==0:return 'fails '+str(len(k)-1)
 return 'passes'
def original():
 P=body(read('results/identity.json')['source_frame']['shape'])
 assert image((1,0,0,1,-2,1),construct(allwords()[0],F(0)))==P
 A=Proof(P);D=read('results/seed-cut.json')
 assert A.check(D)==dict(tuples=21,prefix=16,single=8,pair=8)
 for name,expected in [('seed3',[1,6,12,20]),('alternate3',[1,5,12,20])]:
  x=read('results/'+name+'.json')
  assert body(x['shape'])==P and check_layers(P,x['layers'],3)==expected
 print('PASS original vertex frame, both strict witnesses, independent fourth-layer obstruction')
def positive(J,k):
 w,m,n=J['case'];assert type(m)is int and type(n)is int and n>0 and gcd(abs(m),n)==1
 assert (w,F(m,n))==k
 P=construct(w,F(m,n))
 check_period(P,J['period'])
 profile=check_layers(P,J['strict6'],6)
 return len(P),len(J['period']['maps']),profile
def classify(root=None):
 outcomes=Counter();exact={};tab=[];runs=[0,0]
 dirs={w:Counter()for w in allwords()}
 with gzip.open('results/strips.txt.gz','rt')as f,gzip.open('results/cells.txt.gz','rt')as g:
  pairs=zip(f,g,strict=True)
  if root:
   p=open(root/'strips.out');s=open(root/'cells.out')
  for (w,l,r,t),(first,second)in zip(design(),pairs,strict=True):
   if root:assert next(p)==first and next(s)==second
   a,n=parse(first,w,t);b,m=parse(second,w,t)
   assert a==b
   runs[0]+=n;runs[1]+=m;flag=label(a)
   if flag=='passes':
    assert l==r==t
    if t:
     assert (w,t)not in exact
     exact[w,t]=1
    else:flag='origin'
   outcomes[flag]+=1;dirs[w][flag]+=1
   assert (flag=='invalid')==(w in ('.+...+.......','+....+.+.....','..+..+.+.....') and l>=2)
   tab.append([w,str(t)if l==r else f'({l},{r if r is not None else "inf"})',str(t),flag,str(a[0])])
  if root:
   assert p.readline()==s.readline()=='';p.close();s.close()
 assert len(tab)==17486
 assert outcomes==Counter({'invalid':780,'fails 1':5144,'fails 2':11214,'fails 3':227,'origin':102,'passes':19})
 assert len(exact)==19 and len(set(w for w,t in exact))==17
 print('PASS all parameter cells',dict(outcomes),'nodes',runs)
 txt='word\tcase\trepresentative\tcorner test\tanchor count\n'+''.join('\t'.join(x)+'\n'for x in tab)
 if root:
  with gzip.open('results/sweep.tsv.gz','rt')as f:assert txt==f.read()
 table=[];sizes=Counter();profiles=Counter()
 records=read('results/period-six.json');assert len(records)==len(exact)
 for k,entry in zip(exact,records,strict=True):
  area,order,bounds=positive(entry,k);sizes[order]+=1;profiles[tuple(bounds)]+=1
  table.append('\t'.join([k[0],str(k[1]),str(area),str(order),','.join(map(str,bounds))]))
 details='word\tt\tscaled area\trepresentatives\tlayer sizes\n'+'\n'.join(table)+'\n'
 if root:assert Path('results/exceptions.tsv').read_text()==details
 assert sizes==Counter({1:2,2:11,4:5,6:1})
 print('PASS HNF tilings and strict six',dict(profiles))
 return txt,details
if __name__=='__main__':
 if sys.argv[1]=='input':
  for w,l,h,t in design():print(ticket(w,t))
 elif sys.argv[1]=='seed':original()
 elif sys.argv[1]=='check':classify(Path(sys.argv[2]))
 else:raise ValueError('unknown mode')
