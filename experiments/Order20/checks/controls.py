"""Regression tests. No damaged record enters the affirmative ledger."""
from special import *
from copy import deepcopy
from witness import polygon,build,public
events=[]
def reject(tag,action):
 try:action()
 except (ValueError,TypeError,AssertionError,KeyError,IndexError) as e:
  events.append(tag);return
 raise RuntimeError('Undetected bad input '+tag)
def referrals(work,rows,bytag):
 stale={};fixed={};hard=[]
 for line,bad,good in map(json.loads,(OUT/'invalid-controls.jsonl').open()):
  k,P=unpack(line);assert k==trace(P)and k not in stale and polygon(k)==P
  stale[k]=line
  try:check_period(P,bad)
  except AssertionError:pass
  else:raise ValueError('Old invalid period admitted')
  if good:check_period(P,good);fixed[k]=good
  else:hard.append(line)
 assert len(stale)==205 and len(fixed)==201 and len(hard)==4
 current={}
 with gzip.open(OUT/'periods.jsonl.gz','rb')as f:
  for l in f:
   k=l.split(b'"',2)[1].decode()
   if k in stale:
    assert k not in current
    current[k]=json.loads(l)[1]
 assert current==fixed
 # The four shapes without replacements must fail in both independent relaxations.
 unit='P 444 1 2 1 1\n'
 source=hard+[unit]+[rows[bytag[tag]]for tag in ['10-103','20-15','20-261']]
 run=subprocess.run([work/'grid','sample'],input=''.join(source),text=True,capture_output=True,check=True)
 expected=[0]*4+[1]*4
 result=list(run.stdout.splitlines())
 assert len(result)==len(expected)
 for z,row,v in zip(result,source,expected,strict=True):
  code,n,t,l=map(int,z.split());assert code==int('1'+row.split()[1],5)and n==len(unpack(row)[1])and t==v and l>0
 (work/'demo.ids').write_text('P 444\n')
 test=[work/'audit',work/'demo.ids',work/'demo.txt',work/'demo.ok',work/'demo.no']
 (work/'demo.txt').write_text(''.join(hard+[unit]))
 subprocess.run(test,check=True,capture_output=True)
 assert (work/'demo.ok').read_text()==unit and len((work/'demo.no').read_text().splitlines())==4
 (work/'demo.txt').write_text(unit+rows[bytag['20-15']])
 q=subprocess.run(test,capture_output=True,text=True)
 assert q.returncode==2 and 'unexpected survivor' in q.stderr
 events.append('angular C++ refuses to exclude positive 20-15')
 print('PASS 205 stale period examples rejected, 201 replacements verified, 4 excluded twice, 4 positive half-grid controls')
def within(work):
 D=dict(map(json.loads,gzip.open(OUT/'special.jsonl.gz','rt')))
 rows={unpack(l)[0]:l for l in (OUT/'high.txt').open()}
 bytag={v[0]:k for k,v in read_catalog().items()}
 K=read(OUT/'fourth.json')
 def get(tag):
  k=bytag[tag];row=rows[k];_,P=unpack(row);d=D[k]
  assert polygon(k)==P
  A=Lift(P,run(work/'halves',row));L=A.verify(d,Counter())
  return k,A,L,d
 referrals(work,rows,bytag)
 k,A,L,d=get('20-15')
 for j,f in [('wrong count',lambda z:z['counts'].__setitem__(0,42)),
             ('wrong K2 hash',lambda z:z.__setitem__('B2_sha256','')),
             ('false odd claim',lambda z:z['odd_stars'].append(1)),
             ('wrong orientation',lambda z:z['bodies'][0].__setitem__(1,3)),
             ('missing higher state',lambda z:z['higher'][0].pop()),
             ('missing last test',lambda z:z['higher'].pop())]:
  z=deepcopy(d);f(z);reject(j,lambda:A.verify(z,Counter()))
 e=K[k];Z=e['groups']
 assert Dead(A,Z).close(L)==e['per_root']
 def close(M):
  assert Dead(A,M).close(L)==e['per_root']
 reject('omit all geometric cuts',lambda:close([]))
 for name,change in [('wrong local size',lambda v:v[0][2].__setitem__(0,12**6)),
                     ('bad center count',lambda v:v[0].__setitem__(0,0)),
                     ('odd center',lambda v:v[0][1][0].__setitem__(4,1)),
                     ('duplicate tile',lambda v:v[0][1].append(v[0][1][0]))]:
  V=deepcopy(Z);change(V);reject(name,lambda:close(V))
 purge()
 k,A,L,d=get('10-103')
 Z=K[k]['groups'];assert len(Z)==14
 assert Dead(A,Z,verify_closed).close(L)==K[k]['per_root']
 reject('misuse strict motifs as hole-permitted',lambda:Dead(A,Z))
 V=deepcopy(Z);V[0][2][-1][0][1]+=1
 reject('false void multiplicity',lambda:Dead(A,V,verify_closed))
 purge()
 k,A,L,d=get('15-167')
 rows=d['third']['cuts']
 assert len(rows)==1 and verifythird(A,L,d['third'],Counter())=='outer only'
 def verify(rows,strict=True):allcuts(A,L,rows,strict,Counter())
 reject('cut with no retained prefix',lambda:verify([]))
 reject('closed hole used against outer',lambda:verify(rows,False))
 def find(a):
  if a[0]=='void':return a
  for g,t in a[1]:
   v=find(t)
   if v:return v
 z=deepcopy(rows);find(z[0][2])[1]=[70,65,0]
 reject('void in unbounded complement',lambda:verify(z))
 z=deepcopy(rows);z[0][2][1].pop()
 reject('omit legal donor',lambda:verify(z))
 z=deepcopy(rows);z[0][2][1][0][0][2]=5
 reject('nonisometry in proof tree',lambda:verify(z))
 purge()
def simple():
 X={p['id']:p for p in public()}
 assert len(X)==19
 a=X['20-15'];P=body(a['shape']);L=deepcopy(a['layers'])
 reject('flatten into three levels',lambda:check_layers(P,L[:3],3))
 reject('missing final copy',lambda:check_layers(P,L[:-1]+[L[-1][:-1]],3))
 L[2].append(L[1][0]);reject('repeated placement',lambda:check_layers(P,L,3))
 L=deepcopy(a['layers']);L[1][0][0]=3
 reject('shear',lambda:check_layers(P,L,3))
 L=deepcopy(a['layers']);L[1][0][-1]+=.5
 reject('noninteger witness in unit coordinates',lambda:check_layers(P,L,3))
 W=X['10-103'];T=body(W['shape'])
 reject('count holes as strict 4',lambda:check_layers(T,W['layers'],4))
 reject('flag a complete disk as perforated',lambda:check_layers(P,a['layers'],3,True))
 reject('invalid centroid code',lambda:published('0 1'))
 reject('malformed turn word',lambda:polygon('P_440'))
 reject('incongruent sources',lambda:to_frame(P,body(X['20-261']['shape'])))
 U=body([[0,0,0]])
 G={'hnf':[1,0,1],'maps':[list(I),[0,-1,1,1,1,0]]}
 check_period(U,G);v=build(U,G);assert len(v['layers'])==7
 for name,g in [('nonpositive period',[0,0,1]),('HNF offset',[1,1,1]),('floating HNF',[1,0.,1])]:
  reject(name,lambda:check_period(U,dict(G,hnf=g)))
 reject('duplicate period tiles',lambda:check_period(U,dict(G,maps=[I,I])))
 reject('missing fundamental residue',lambda:check_period(U,dict(G,maps=[I])))
if __name__=='__main__':
 assert len(sys.argv)==2
 simple();within(Path(sys.argv[1]).resolve())
 print('PASS',len(events),'additional negative controls')

