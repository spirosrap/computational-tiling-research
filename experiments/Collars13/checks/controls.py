"""In-memory rejection tests and independent unit-boundary checks."""
from algebra import *
import ports,reduction,reverse,lines,circles
from copy import deepcopy
from query import answer,Q,expansion
neg=[]
def bad(name,fn,*args):
 try:fn(*args)
 except (AssertionError,KeyError,IndexError,ValueError,StopIteration):neg.append(name);return
 raise AssertionError("Accepted corrupt evidence "+name)
def trace(D,L):
 # Disjointness of the full period lift is already checked by centroid residues.
 # Check actual disks from elementary directed edges without any gluing data.
 W=t.polygon(L);sides=[]
 for p,d,n in zip(W[:13],t.D,L,strict=True):
  for h in range(n):
   q=t.add(p,t.U[d]);sides.append((p,q));p=q
 B=set();tiles=set();corners=set()
 for ell,group in enumerate(D['layers']):
  old=corners
  for g in group:
   M=g[:4];v=tuple(map(int,g[4:]))
   assert tuple(g)not in tiles
   tiles.add(tuple(g))
   tr=lambda z:t.add(t.act(M,z),v)
   H=[(tr(a),tr(b))for a,b in sides]
   assert ell==0 or any(z in old for z,w in H)
   if M[0]*M[3]<M[1]*M[2]:H=[(q,p)for p,q in H]
   for p,q in H:
    assert (p,q)not in B
    if (q,p)in B:B.remove((q,p))
    else:B.add((p,q))
  follow=dict(B);corners=set(follow)
  assert B and len(follow)==len(B) and set(follow.values())==corners and old.isdisjoint(corners)
  w=next(iter(follow));h=w
  for _ in range(len(B)):h=follow.pop(h)
  assert h==w and not follow
 return True

def run():
 A=checked();B=load('models.json')
 assert len(pin())==20 and not classify(t.L,A)
 assert all(ports.other(ports.other(h))==h for h in range(52))
 # A valid control must survive all necessary checks. Include the
 # original and the sign ties as well as all period examples.
 examples=[tuple(z['example'])for z in B]+[t.L,(1,2,1,1,2,1,1,1,1,1,2,1,1)]
 inputs=[reduction.Domain(v,(),(),(v,),(v,),())for v in examples]
 V=ports.rules(3)
 assert reduction.analyze(inputs,V)[0]==(1<<len(inputs))-1
 P=V.copy();P[ports.terminal(3,5)]=[]
 assert not reduction.analyze(inputs,P)[0]
 M=circles.simplify(circles.records());M.pop((3,20,3,99))
 bad('missing terminal in other orientation',circles.compare,M)
 bad('skipped depth',ports.pair,3,0,1,2)
 bad('double flat',ports.knot,[(2,2,1,6)])
 bad('vacuous residual',reduction.read_tree,['AAAAAAAAAAAAA free 0'],[])
 L=load('proofs.json')
 bad('omitted certificate',reduction.read_tree,(root/'residual.txt').read_text().splitlines(),L[:-1])
 def single(x):
  p,w,n,c=x
  return reduction.read_tree([f'{p} {w} {n}'],[x])
 def entry(kind):
  return deepcopy(next(x for x in L if (x[-1][0]if type(x[-1])is list else x[-1])==kind))
 g=entry('geometry')
 x=deepcopy(g);x[-1][1][0][1]+=1
 bad('bad extreme ray',single,x)
 bad('false seed',single,g[:3]+['seed'])
 bad('false linear',single,g[:3]+['linear'])
 bad('wrong dimension',single,g[:2]+[g[2]+1,g[-1]])
 bad('fake periodic',single,g[:3]+['T1'])
 x=entry('branch')
 bad('empty disjunction',single,x[:3]+[['branch']])
 bad('noncrossing cut',single,x[:3]+[['branch',['AAA','linear']]])
 bad('same cut twice',single,x[:3]+[['branch',x[-1][1],x[-1][1]]])
 bad('bad cut code',single,x[:3]+[['branch',['XZB','linear']]])
 bad('spurious zero root',lines.check_order,(1,)*13,t.L,[0])
 assert not lines.valid('ABCDEFGHIJKLM',(t.L,))
 assert all(x in [1,2]for x in t.L)
 # Counterfactual claim of a contradiction for feasible controls
 impossible=inputs[0]
 assert reduction.analyze([impossible],V)[0]
 bad('rejected achievable domain',reverse.reject,[((examples[0],),set())],circles.simplify(circles.records()))
 bad('one missing model',verify,B[:-1])
 bad('missing tie model',verify,B[:26]+B[27:])
 print('PASS ray tests including all models, seed and extra tie')
 for k,h in enumerate(B):
  y=deepcopy(h);y['model']['p'][0][4]+=1
  bad('period shift '+str(k+1),rule,y)
 def trial(name,change,j=0):
  y=deepcopy(B[j]);change(y);bad(name,rule,y)
 trial('orientation',lambda o:o['model']['r'][-1].__setitem__(0,7))
 trial('example',lambda o:o['example'].__setitem__(0,0))
 trial('order',lambda o:o.update(condition='J>F'),18)
 trial('condition',lambda o:o.update(condition='JFM'))
 trial('equation',lambda o:o.update(require='AC DL GI'))
 trial('gap',lambda o:o['model']['x'][-1].__setitem__(1,50))
 trial('missing atom',lambda o:o['model']['p'].pop())
 trial('two mates',lambda o:o['model']['p'].append(o['model']['p'][0]))
 trial('omitted copy',lambda o:o['balls'][5].pop())
 trial('same copy',lambda o:o['balls'][3].append(o['balls'][3][0]))
 trial('wrong root',lambda o:o['balls'][0][0].__setitem__(1,1))
 trial('false extra freedom',lambda o:o.update(condition='-'),40)
 z=deepcopy(B[0]['model']);z['x'][0]=[0]*13;z['x'][1]=[0]*13
 bad('zero covolume',torus,z,B[0]['example'])
 y=B[0];v=y['example']
 assert t.simple(v)and torus(y['model'],[3*x for x in v])==9*torus(y['model'],v)
 for j,T in enumerate(B,1):
  V=T['example'];u=answer([Q(x,3)for x in V])
  assert u['result']=='periodic'and u['model']==j
  output=expansion(T['model'],V,T['balls'])
  assert trace(output,V)
  if j==40:
   output['layers'][-1].pop(0)
   bad('open outer disk',trace,output,V)
 I=[1,2,1,1,2,1,1,1,1,1,2,1,1]
 z=answer(I)
 assert {19,20,29,30}<=set(z['subspaces']) and 27 in z['applicable_models']
 assert answer(B[32]['example'])['subspaces']==[21,22]
 assert answer([Q(x)for x in (4,7,4,13,10,2,1,12,1,15,6,9,10)])['result']=='no plane tiling'
 z=answer(t.L)
 assert z['result']=='no plane tiling'and len(z['failed_linear_rows'])==33 and z['Hh_upper']==3
 assert all(t.dot(q,t.L)for q in z['failed_linear_rows'])
 bad('closure',answer,[1]*13)
 bad('self intersection',answer,[7,22,13,2,2,5,4,15,23,3,5,9,19])
 print('PASS 41 models at scale 1/3, integer disks, ties and mismatch rows')
 print('PASS rejected controls',len(neg))
if __name__=='__main__':run()
