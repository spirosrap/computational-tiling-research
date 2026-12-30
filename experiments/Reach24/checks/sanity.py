"""Checks with certifiably positive patches and actual early exclusions."""
from streams import *
def go(work):
 unit=3*int('1444',5)
 positive=[unit]
 negative=[]
 for n in orders:
  book=read(OUT/f'{n}.ledger.json')
  good=[3*int('1'+k[2:],5)for k,_,_,_,answer,*_ in book['ledger']if answer]
  good.append(next(period_records(n,'per'))[0])
  positive+=good
  cuts=(OUT/f'{n}.sample').read_bytes()
  assert len(cuts)==8*32
  negative.extend(v for (v,)in iter_unpack('<Q',cuts))
 assert len(set(positive+negative))==len(positive+negative)
 raw=lambda vals:b''.join(pack('<Q',v)for v in vals)
 s=subprocess.run([work/'sanity'],input=raw(positive+negative),capture_output=True,check=True)
 for i,(val,line)in enumerate(zip(positive+negative,s.stdout.splitlines(),strict=True)):
  p,a,b,c=map(int,line.split());assert p==val
  if i<len(positive):assert a and b and c
  else:assert not a or not c
 assert int(s.stdout.splitlines()[0].split()[2])in (1,2)
 assert any(int(l.split()[2])==2 for l in s.stdout.splitlines())
 # The unit and at least one verified chain should remain possible even
 # in the uncapped independent microtriangle test.
 query=positive[:2]
 z=subprocess.run([work/'grid','sample','0'],input=raw(query+negative),capture_output=True,check=True)
 assert z.stdout==raw(query)
 print('PASS angular checks on',len(positive),'known positives,',len(negative),'negatives, referral guard, independent grid on two positives and all negative controls')
if __name__=='__main__':go(Path(sys.argv[1]))
