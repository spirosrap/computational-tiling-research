"""Reconcile all production rows. Prepare a fast positive replay without enumeration."""
from cases import *
from array import array
from struct import unpack_from,iter_unpack,pack
import hashlib
if not __debug__:raise RuntimeError('Require assertions')
assert sys.byteorder=='little'
def hashfile(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for buf in iter(lambda:f.read(4<<20),b''):h.update(buf)
 return h.hexdigest()
def manifest(name,w):
 done=set()
 for s in (OUT/name).read_text().splitlines():
  h,n=s.split('  ');assert n not in done
  done.add(n);assert hashfile(w/n)==h,n
 assert done;print('PASS hashes',name,sorted(done))
def period_records(n,ext):
 data=(OUT/f'{n}.{ext}').read_bytes();i=0
 while i<len(data):
  k,m,w,b=unpack_from('<QBBB',data,i);i+=11
  assert 1<=m<=12 and 0<=b<w and (n*m)%(2*w)==0 and k%3==0 and k
  h=n*m//(2*w)
  end=i+3*(m-1);assert end<=len(data)
  yield k,m,w,b,h,data[i:end]
  i=end
 assert i==len(data)
def extract(record):
 k,m,w,b,h,delta=record
 maps=[I]
 for r,x,y in iter_unpack('BBB',delta):
  assert r<12 and x<w and y<h
  (a,c),(u,v)=VECT[r%6],VECT[(r+(1 if r<6 else -1))%6]
  maps.append([a,u,c,v,x,y])
 assert len(maps)==m
 return {'hnf':[w,b,h],'maps':maps}
def submit(n,work):
 # A subsequence of real witnesses suffices for corruption tests.
 # All records are independently checked by the C++ quotient checker.
 buf=array('Q');rep={};t=Counter()
 for ext in ('per','ext'):
  for item in period_records(n,ext):
   k,m=item[:2];buf.append(k);t[m]+=1
   rep.setdefault((ext,m),item)
 assert buf.itemsize==8
 hh=(OUT/f'{n}.high').read_bytes()
 assert len(hh)%8==0
 buf.frombytes(hh);assert len(buf)==len(set(buf))
 with (work/f'{n}.positive').open('wb')as f:buf.tofile(f)
 def decoded(r):
  return subprocess.run([work/'unpack','1'],input=r,capture_output=True,check=True).stdout.decode()
 assert decoded(hh)==(OUT/f'{n}.checked').read_text()
 rows=decoded(b''.join(pack('<Q',r[0])for r in rep.values())).splitlines()
 bad=0
 for line,record in zip(rows,rep.values(),strict=True):
  tag,P=unpack(line);assert tag==trace(P)and len(P)==n and int('1'+tag[2:],5)*3==record[0]
  d=extract(record);check_period(P,d)
  for z in ('wrong area','lost copy','invalid orientation','excess shear'):
   x=deepcopy(d)
   if z=='wrong area':x['hnf'][2]+=1
   if z=='lost copy':x['maps'].pop()
   if z=='invalid orientation':x['maps'][0]=[1,1,0,1,0,0]
   if z=='excess shear':x['hnf'][1]=x['hnf'][0]
   reject(lambda:check_period(P,x));bad+=1
  if len(d['maps'])>=2:
   x=deepcopy(d);x['maps'][1]=x['maps'][0]
   reject(lambda:check_period(P,x));bad+=1
 assert bad>=4
 print('PASS order',n,'periods',sum(t.values()),'independent period samples',len(rep),'rejections',bad)
 return [t[i]for i in range(13)]
def lines(f):return f.read_text().splitlines()
def row(n,work):
 U=lines(OUT/f'{n}.all')[-7:]
 line=U[0].split();assert line[:3]==['order',str(n),'simple']and line[4:]==['mode','all','skipped','0']
 simple=int(line[3]);vectors=[]
 for s,name in zip(U[1:6],['stored','closed','calls','maximum','periods'],strict=True):
  h,*rest=s.split();assert h==name
  vectors.append(list(map(int,rest)))
 groups,coarse,_,_,positive=vectors
 assert len(groups)==3 and len(coarse)==5 and len(positive)==13
 p=U[-1].split();assert p[::2][:4]==['joint','periodic','roots','alternate']and p[8:10]==['disk','triangles']
 hard,good,roots,alternate,faces=map(int,p[1:8:2]+p[-1:])
 assert hard==len(lines(OUT/f'{n}.checked'))
 assert groups[0]==hard+good+sum(coarse)
 assert sum(groups)==simple and sum(positive)==good
 remaining=sum(coarse)
 G=lines(OUT/f'{n}.grid')[-4:]
 assert G[0]==f'order {n} cases {remaining} unresolved 0'
 assert sum(int(s.split()[3])for s in G[1:])==remaining
 n0,dsize,m1,m2,waiting=map(int,lines(OUT/f'd{n}.log')[-1].split())
 assert (n0,dsize,m1,m2,waiting)==(n,simple,groups[1],groups[2],groups[0])
 j='2122'if n in (21,22)else str(n)
 T=lines(OUT/f'g{j}.log')
 a,=[list(map(int,s.split()))for s in T if s.startswith(str(n)+' ')]
 q,fixed,free,orbits,holes,x,y,z=a
 assert q==n and fixed==orbits and free==simple+holes
 assert [x,y,z]==[m1,m2,waiting]
 high=read(OUT/f'{n}.ledger.json')
 assert high['order']==n and hard==high['total']==high['below3']+high['strict3']+high['outer3']
 assert len(high['ledger'])==hard
 assert positive==submit(n,work)
 return [n,free,holes,simple,m1,m2,remaining,hard,good,faces,high['outer3'],high['strict3'],simple-good]
def collect(work):
 A=[row(n,work)for n in orders]
 for j in (['2122','23']if 21 in orders else ['24']):
  q=[a for a in A if str(a[0])in j]
  n=sum(a[3]for a in q);m1=sum(a[4]for a in q);m2=sum(a[5]for a in q)
  expected=f'PASS exactly {n} distinct, equal keys and classifications {n-m1-m2} {m1} {m2}'
  assert lines(OUT/('equal'+j))==[expected]
  assert int(lines(OUT/f'cmp{j}.log')[-1].split()[-1])==n
 with (work/'table.tsv').open('w')as f:
  print('n free perforated simple no_donor incompatible early_no3 referrals periodic disk_triangles outer3_only strict3 nontilers'.replace(' ','\t'),file=f)
  for a in A:print(*a,sep='\t',file=f)
def compare(n,work):
 A=lines(OUT/f'{n}.all')[-7:]
 B=lines(work/f'{n}.result')[-7:]
 assert A[-2:]==B[-2:]
 assert B[0].endswith('mode positive skipped 0')
 assert (work/f'{n}.checked').read_bytes()==(OUT/f'{n}.checked').read_bytes()
 print('PASS order',n,'every quotient and complete strict-six prefixes')
if __name__=='__main__':
 action=sys.argv[1];work=Path(sys.argv[2])
 if action=='prepare':collect(work)
 elif action=='positive':compare(int(sys.argv[3]),work)
 elif action=='hash':manifest(sys.argv[3],work)
 else:raise ValueError(action)
