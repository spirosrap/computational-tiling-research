"""Force both early rejection programs to process positive cases (no skip)."""
from indexed import *
import subprocess,sys
from struct import pack,iter_unpack
def label(k):return 3*int('1'+k[2:],5)
def check(n,work):
 records=read(OUT/f'{n}.details.json')
 public=catalogue(n)
 keys=[k for k,(tag,a,b,P)in public.items()if a==b==2][:8]
 new=[r['key']for r in records['positive']]
 keys+=new
 assert len(keys)>=8 and len(keys)==len(set(keys))
 raw=b''.join(pack('<Q',label(k))for k in keys)
 pool=[z for z, in iter_unpack('<Q',(OUT/f'{n}.high').read_bytes())]
 tags=set(map(label,keys));assert tags<=set(pool)
 marker=pack('<Q',next(x for x in pool if x not in tags))
 key=work/'skip';key.write_bytes(marker)
 def cmd(args,buf):
  z=subprocess.run([work/args[0],*map(str,args[1:])],input=buf,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
  assert z.stdout==raw,(args,len(raw),len(z.stdout))
  return z.stderr.decode()
 for name,v,mode in [('fans',540,0),('fans',15000,1),('explore',100000,1),('explore',1,1)]:
  msg=cmd([name,2,v,mode],raw)
  assert 'absent 0 'in msg
  if v==1:assert f'undecided {len(tags)} 'in msg
 for typ in ['sample','gaps']:
  out=cmd(['grid2',typ,n if n>20 else 0,key],marker+raw)
  assert f'cases {len(tags)} unresolved {len(tags)}'in out and 'skipped 1 late records'in out
 # In uncapped grid-only mode, the verifier must *abort* on its first
 # unclassified item. Sample mode above accepts all and emits them.
 z=subprocess.run([work/'grid2','grid',str(n if n>20 else 0),key],input=marker+raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert z.returncode==2 and z.stdout==b'' and b'unresolved ' in z.stderr
 print('PASS',n,len(keys),'positive controls, both routes, tiny-cap referrals, including',len(new),'extra shapes')
if __name__=='__main__':
 for n in orders:check(n,Path(sys.argv[1]))

