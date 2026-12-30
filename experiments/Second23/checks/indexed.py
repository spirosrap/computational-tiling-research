"""Join verified inputs by hash and the complete early/referral tables."""
from extras import *
def digest(path):
 h=sha256()
 with path.open('rb')as f:
  for b in iter(lambda:f.read(4<<20),b''):h.update(b)
 return h.hexdigest()
def periods(path):
 from struct import pack
 N=0
 with gzip.open(OUT/'periods.jsonl.gz','rt')as stream,(path/'period20').open('wb')as out:
  for row in stream:
   k=json.loads(row)[0];assert k.startswith('P_')
   out.write(pack('<Q',3*int('1'+k[2:],5)));N+=1
 assert N==665401
def audit_input(n,p):
 assert digest(p/f'd{n}.bin')==settings[f'direct{n}']
 file=(OUT if n==20 else p)/f'{n}.base'
 assert file.stat().st_size==8*settings['base_lengths'][str(n)]
 assert digest(file)==settings['base'][str(n)]
 print('PASS matched upstream enumeration',n,file.stat().st_size//8)
def early(n,p):
 a,b=settings['early'][str(n)]
 assert digest(p/f'{n}.a')==a and digest(p/f'{n}.b')==b
 assert (p/f'{n}.high').read_bytes()==(OUT/f'{n}.high').read_bytes()
 print('PASS depth-two survivors',n)
def check_table():
 for n in orders:
  info=read(OUT/f'{n}.details.json');T=info['stats']
  count=settings['base_lengths'][str(n)]
  high=(OUT/f'{n}.high').stat().st_size//8
  assert high==T['referrals']==len((OUT/f'{n}.k2').read_text().splitlines())
  assert count>high
  tail=(OUT/f'{n}.grid').read_text().splitlines()[-5:]
  assert tail[0]==f'skipped {high} late records'
  assert tail[1]==f'order {0 if n==20 else n} cases {count-high} unresolved 0'
  assert sum(int(s.split()[3])for s in tail[2:])==count-high
  print('PASS table',n,count,high,T['catalogue'],T['no K2'],T['outside keys'],len(info['positive']))
if __name__=='__main__':
 command=sys.argv[1];p=Path(sys.argv[2])
 if command=='periods':periods(p)
 elif command=='check':check_table()
 else:
  n=int(sys.argv[3]);assert n in orders
  if command=='basis':audit_input(n,p)
  elif command=='early':early(n,p)
  else:raise ValueError(command)
