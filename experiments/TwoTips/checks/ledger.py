"""Reconstruct the release partition from the full simple-boundary lists. Every claimed period is checked cell by cell."""
import gzip,hashlib,sys
from verify import *
REJ='9b2c8e845f432f663fe9da52ddb5333e6dcc47a1b14f34da6f00441ef50fa294'
LIVE='b3fa2bc77b02464bb583fcc523fd8999afc7c619d92d197c271f7982ac58b596'
def digest(f):
 h=hashlib.sha256()
 with open(f,'rb')as stream:
  for b in iter(lambda:stream.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def decode(line):
 a,w,n,s,*v=line.split();assert a=='T'and set(w)<=set('01234') and w.count('4')==1
 v=list(map(int,v));assert len(v)==2*int(n)
 x,y=v[::2],v[1::2];z=[i+j for i,j in zip(x,y)]
 assert sum(sorted(max(q)-min(q)+1 for q in (x,y,z))[:2])==int(s)<=29
 assert all(i%3==j%3!=0 for i,j in zip(x,y))
 P=body([(i//3,j//3,i%3-1)for i,j in zip(x,y)])
 return 'T_'+w,P
def angular(row):
 k,r,plain,*levels=row.split();r=int(r);plain=int(plain);levels=list(map(int,levels))
 assert 0<r<2048 and 0<=plain<=levels[0]and 1<=len(levels)<=4
 for n,m in zip(levels,levels[1:]):assert n>=m>=0 and n>0
 if not levels[0]:return k,2
 if len(levels)>=2 and not levels[1]:return k,3
 assert len(levels)>=2
 return k,4
def partition(root):
 assert digest(root/'rejected.txt')==REJ and digest(root/'survived.txt')==LIVE
 T={};A={};G={};tally=Counter();sizes=Counter()
 with gzip.open('results/periods.jsonl.gz','rt')as stream:
  for k,v in map(json.loads,stream):
   assert k not in T and set(v)=={'maps','hnf'};T[k]=v
 with gzip.open('results/angular.txt.gz','rt')as stream:
  for row in stream:
   k,level=angular(row);assert k not in T and k not in A
   A[k]=row;tally[level]+=1
 with open('results/high.txt')as stream:
  for row in stream:
   k,P=decode(row);assert k not in G and angular(A[k])[1]==4;G[k]=row
 assert (len(T),len(A),len(G),tally[4])==(168378,12457,237,237)
 count=Counter()
 with open(root/'survived.txt')as stream,open(root/'support.in','w')as support,open(root/'angular.in','w')as quick,open(root/'angular.expect','w')as expected:
  last=''
  for row in stream:
   k='T_'+row.split(' ',2)[1];assert k>last;last=k
   if k in T:
    key,P=decode(row);assert k==key
    W=T.pop(k);check_period(P,W)
    sizes[len(W['maps'])]+=1;count['period']+=1
   elif k in A:
    if k in G:assert G.pop(k)==row
    quick.write(row);expected.write(A.pop(k));count['angular']+=1
   else:support.write(row);count['support']+=1
 assert not T and not A and not G
 assert count==Counter(support=2584088,period=168378,angular=12457)
 print('PASS boundary digests, ledger, periods',sorted(sizes.items()),'angular stages',sorted(tally.items()),flush=True)
def decisions(root):
 expected=read('results/support-summary.json')
 assert digest(root/'support.out')==expected['sha256']
 count=0;nodes=0
 with open(root/'support.in')as rows,open(root/'support.out')as stream:
  for line,result in zip(rows,stream,strict=True):
   k,flag,n=result.split()
   assert k=='T_'+line.split(' ',2)[1] and flag=='0' and int(n)>0
   nodes+=int(n);count+=1
 assert nodes==expected['nodes'] and count==expected['failures']==2584088
 with open(root/'angular.out')as a,open(root/'angular.expect')as b:
  for u,v in zip(a,b,strict=True):assert u==v
 print('PASS uncapped exclusions',count,'support cases',nodes,'DFS nodes. All 12,457 angular rows reproduced.')
if __name__=='__main__':
 assert sys.argv[1]in ('partition','decisions')
 (partition if sys.argv[1]=='partition'else decisions)(Path(sys.argv[2]))
