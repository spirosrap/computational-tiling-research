"""Bad examples must fail for geometric or certificate reasons."""
from doors import *
from copy import deepcopy
def fail(label,fn,*args):
 try:fn(*args)
 except AssertionError:return label
 raise ValueError('Invalid control passed '+label)
def checks():
 z=read(OUT/'doors.json');log=[]
 for tag in NAMES:
  c=read(OUT/(tag+'.json'))
  P=source(c,tag,BASE/'source');U=scale(P)
  q=deepcopy(c);q['lines'][0]+=2
  log.append(fail('line',source,q,tag,BASE/'source'))
  q=deepcopy(c);q['source'][1]='Hc = 2 Hh = 2'
  log.append(fail('label',source,q,tag))
  G=c['strict_doubled']
  H=deepcopy(G)
  H[2].remove(next(g for g in H[2]if not even(g)))
  log.append(fail('missing shifted contact',check_layers,U,H,2))
  log.append(fail('exposed edge',edges.test,edges.triangles(c['source'][0]),H,True))
  H=deepcopy(G);H[2][0]=H[2][1]
  log.append(fail('duplicate',check_layers,U,H,2))
  H=deepcopy(G);H[1][0][0]=4
  log.append(fail('distortion',check_layers,U,H,2))
  log.append(fail('holes as strict',check_layers,P,c['registered'],2))
  log.append(fail('strict as actual holes',check_layers,U,G,2,True))
  # Remove one outgoing branch from a registered obstruction.
  tree=c['cuts'][0];D=Local(P,False);S=D.necessary()
  X=P.union(*(D.tile[j]for j in S[0]))
  assert tree[1];tree[1].pop()
  log.append(fail('omitted unit pose',unit,P,X,tree))
  r=z[tag];A=type('Geometry',(),{})()
  A.P=scale(unpack(r['row'])[1]);A.F=list(map(pose,r['g']));A.S=r['stars'];A.odd=[]
  i,opt,h,w=r['cuts'][0]
  log.append(fail('missing alternative',check_dag,A,h,opt[1:],None,None,[i]))
  changed=deepcopy(h)
  row=next(q for q in changed[1][0][1]if q[0]<0 and q[-1])
  row[-1].pop()
  log.append(fail('missing doubled arc',check_dag,A,changed,opt,None,None,[i]))
  bad=deepcopy(h);bad[0][0][1]=3
  log.append(fail('illegal isometry',check_dag,A,bad,opt,None,None,[i]))
  bad=deepcopy(h);bad[1][0][1][-1][2]=0
  log.append(fail('no saturated pivot',check_dag,A,bad,opt,None,None,[i]))
  purge()
 # Unsupported simultaneous conjunction. The previous members
 # at a root agree individually but cannot coexist as a union.
 c=read(OUT/'20-205.proof.json')['euclidean']['no_three']
 assert sum(all(menu for _,menu in r['choices'])for r in c)==2
 assert Counter(log)=={a:len(NAMES)for a in set(log)}
 print('PASS',len(log),'corruptions',dict(Counter(log)))
if __name__=='__main__':checks()
