"""Secondary integrity check of the primary-stage concatenation for group 24."""
from indexed import *
def check(work=None):
 assert orders==[24]
 files=read(OUT/'24.passes.json')
 labels=[x['tag']for x in files]
 assert labels==['first','second','third','last','tail']
 for f in files:
  p=OUT/('24'+f['tag']+'.log')
  L=p.read_text().splitlines()
  assert L[-1]=='PASS batch '+f['tag']
  rows=[s.split()for s in L if ' absent 'in s]
  for a,b,z in zip(['base','a','b'],['a','b','high'],rows,strict=True):
   assert z[1::2]==['absent','local','undecided','steps']
   m,d,g,c,k=map(int,z[::2])
   assert d+g+c==m and 8*m==f[a][0] and 8*(g+c)==f[b][0]
 assert sum(r['base'][0]for r in files)==8*settings['base_lengths']['24']
 tail=OUT/'up24.high'
 assert [tail.stat().st_size,digest(tail)]==files[-1]['base']
 for ext in (['base','a','b','high']if work else ['high']):
  path=(work or OUT)/('24.'+ext)
  with path.open('rb')as z:
   for data in files:
    n,expected=data[ext]
    assert n>=0 and n%8==0
    h=sha256()
    while n:
     buf=z.read(min(n,4<<20));assert buf
     h.update(buf);n-=len(buf)
    assert h.hexdigest()==expected
   assert not z.read(1)
 print('PASS order-24 production partitions',labels,'full inputs'if work else 'referral list and counters')
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else None)
