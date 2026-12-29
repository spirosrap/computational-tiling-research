"""Controls for cohort completeness, integer hypotheses, phases and area."""
from copy import deepcopy
from catalog import *
from mixed import *
def reject(fn,*args):
 try:fn(*args)
 except AssertionError:return 1
 raise ValueError('Bad control accepted by '+fn.__name__)
def main():
 data=json.load(gzip.open(OUT/'resolved.gz'))
 roots={a['tag']:a for a in data}
 negative=reject(cohort,data[:-1],files()[0])
 test=deepcopy(data[0]);test['raw']=data[1]['raw']
 negative+=reject(cohort,[test,*data[1:]],files()[0])
 def geom(r):
  return SimpleNamespace(P=scale(unpack(r['row'])[1]),S=r['stars'],F=list(map(pose,r['g'])),odd=r['odd'])
 for tag in ['10-15','15-47','20-31','21-335','23-261','24-39']:
  r=roots[tag];A=geom(r);G=r['registered']
  negative+=reject(check_layers,A.P,G,2,False)
  bad=deepcopy(G);bad[-1].pop()
  negative+=reject(check_layers,A.P,bad,2,True)
  cert=deepcopy(r['unshifted_first'])
  cert[1].pop()
  negative+=reject(check_dag,A,cert)
  cert=deepcopy(r['unshifted_first'])
  k=next(u for _,seq in cert[1]for u in seq if u[0]<0 and u[3])
  k[3].pop()
  negative+=reject(check_dag,A,cert)
  cert=deepcopy(r['unshifted_first']);cert[0][0][0]=7
  negative+=reject(check_dag,A,cert)
  purge()
 def walk(t):
  if t=='old':return
  if t[0]=='area':yield ('area',t);return
  if t[0]=='cover':yield ('cover',t);return
  yield ('row',t)
  for _,child in t[3]:yield from walk(child)
 mixed=read(OUT/'mixed.json');errors=Counter()
 for tag,ts in mixed.items():
  A=geom(roots[tag])
  for i,t in ts:
   if t=='old':continue
   if not errors['earlier hole']:
    negative+=reject(check_mixed,A,i,'old',False);errors['earlier hole']+=1
   for kind,q in list(walk(t)):
    if kind=='area' and q[1][-1] and errors['slope']<4:
     q[1][-1]+=1;negative+=reject(check_mixed,A,i,t,False);q[1][-1]-=1;errors['slope']+=1
    if kind=='row'and q[3] and errors['arc']<4:
     item=q[3].pop();negative+=reject(check_mixed,A,i,t,False);q[3].append(item);errors['arc']+=1
     z=q[2];q[2]=3;negative+=reject(check_mixed,A,i,t,False);q[2]=z;errors['flat']+=1
    if kind=='cover' and not errors['cover']:
     q[1][-1]+=2;negative+=reject(check_mixed,A,i,t,False);q[1][-1]-=2;errors['cover']+=1
  purge()
 assert errors==Counter({'earlier hole':1,'slope':4,'arc':4,'flat':4,'cover':1})
 assert negative==46
 print('PASS',negative,'corruptions including',errors)
if __name__=='__main__':main()
