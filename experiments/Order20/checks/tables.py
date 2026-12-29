"""Final count identities. For --grid compare all keys in both exhaustive decision streams in order."""
from data import *
def check_results(root):
 er=(root/'20.log').read_text().splitlines()[3:]
 dr=(root/'direct20.log').read_text().splitlines()[2:]
 ar=(root/'angular.log').read_text().splitlines()[1:-1]
 assert len(er)==len(ar)==len(dr)==20
 special=read(root/'special.json')
 extra=Counter(x[1]for x in special['ledger'])
 high=Counter()
 for tag,(word,c,h,levels,pose0)in special['positive'].items():
  n=int(tag.split('-')[0])
  high[n,'hc']+=c>=3;high[n,'hh']+=h>=3
  high[n,'fc']+=c>=4;high[n,'fh']+=h>=4
 totals=[0]*15
 print('n','fixed','free','holes','simple','empty','incompatible','angular','special','periodic','nontiler_disks','Hc3+','Hh3+','Hc4+','Hh4+',sep='\t')
 for i,(e,d,a)in enumerate(zip(er,dr,ar),1):
  n,f,u,z,h,t,v,r=map(int,e.split());assert i==n and f==z and h+t+v+r==u
  assert list(map(int,d.split()))==[n,u-h,t,v,r]
  j,p,g,b,c,n0,n1,w0,w1=map(int,a.split());assert n==j and p+g+b+c==r and g==extra[n]
  assert n0>=b and n1>=c and w0<=3500
  X=[n,f,u,h,u-h,t,v,b+c,g,p,u-h-p,high[n,'hc'],high[n,'hh'],high[n,'fc'],high[n,'fh']]
  assert X[10]==t+v+b+c+g and X[6]>=0 and X[10]>=X[12]>=X[11]>=X[13]
  assert X[12]>=X[14]>=X[13]
  totals=[a+b for a,b in zip(totals,X)]
  print(*X,sep='\t')
 assert totals[1:]==[265295357,22115933,3878369,18237564,3125768,5930063,8516223,109,665401,17572163,12,18,1,2]
 print('all',*totals[1:],sep='\t')
def against(root):
 with (root/'negative.txt').open('rb')as a,(root/'grid-all.txt').open('rb')as b:
  t=0
  for x,y in zip(a,b,strict=True):
   p=x.split();q=y.split()
   assert len(p)==len(q)==4 and p[:2]==q[:2]and p[2]in (b'0',b'1')and q[2]==b'0'and int(q[3])>0 and int(p[3])>0
   t+=1
 assert t==8516223
 print('PASS identical case keys in both geometries',t)
if __name__=='__main__':
 assert len(sys.argv)==3
 if sys.argv[1]=='--grid':against(Path(sys.argv[2]))
 else:assert sys.argv[1]=='--table';check_results(Path(sys.argv[2]))
