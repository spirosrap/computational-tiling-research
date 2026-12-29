"""Extract exact placements in Kaplan coordinates or build strict coronas from an HNF quotient."""
from data import *
from holes import holes
from periods import raw
import gzip
def public():
 D=dict(map(json.loads,gzip.open(OUT/'special.jsonl.gz','rt')))
 for key,(tag,c,h,pairs)in read_catalog().items():
  if tag=='20-15':records=[read(OUT/(q+'.json'))for q in ['seed3','alternate3']]
  elif tag=='20-261':records=[read(OUT/'control-20-261.json')]
  elif tag=='10-103':records=[read(OUT/'ten.json')]
  else:
   l=next(l for l in (OUT/'high.txt').open() if l.split()[1]==key[2:])
   _,P=unpack(l);u=D[key]['third']
   W=u['strict'if h==c else 'outer']
   assert all((g[-2]|g[-1])%2==0 for L in W for g in L)
   records=[{'shape':sorted(P),'layers':[[g[:4]+[g[-2]//2,g[-1]//2] for g in L]for L in W]}]
  for j,d in enumerate(records):
   T=published(pairs);P=body(d['shape'])
   f=to_frame(T,P);r=inverse(f)
   G=[[list(compose(r,compose(pose(g),f)))for g in L]for L in d['layers']]
   sizes=check_layers(T,G,h,c<h)
   X=set().union(*(image(pose(g),T)for layer in G for g in layer))
   holes_list=holes(X)
   assert bool(holes_list)==(h>c)
   yield {'id':tag+('-alt' if j else ''),'word':key,'shape':sorted(T),'sizes':sizes,
          'strict_through':c,'outer_through':h,'layers':G,'holes':holes_list}
def polygon(word):
 # Reconstruct by the oriented perimeter as a barrier on the dual graph.
 # Each left triangle is interior. Fill by crossing all non-boundary edges.
 assert word.startswith('P_')
 w=word[2:];assert 3<=len(w)<=22 and set(w)<=set('01234')
 p=(0,0);d=0;E=set();v=set()
 for i,c in enumerate(w):
  if i:d=(d+int(c)-2)%6
  x,y=p;a,b=VECT[d]
  p=x+a,y+b
  E.add(frozenset(((x,y),p)))
  if not i:v.add((0,0,0))
 assert len(E)==len(w) and p==(0,0)
 Q=list(v)
 for t in Q:
  for u in edge(t):
   if u in v or vertices(u)&vertices(t) in E:continue
   v.add(u);Q.append(u);assert len(Q)<=20
 P=frozenset(Q)
 disk(P);assert trace(P)==word
 return P
def build(P,G,d=6):
 check_period(P,G)
 w,b,h=G['hnf'];copies={}
 for motion in G['maps']:
  g=pose(motion)
  for x,y,k in image(g,P):
   v,y=divmod(y,h);u,x=divmod(x-v*b,w)
   r=x,y,k
   assert r not in copies
   copies[r]=compose((1,0,0,1,-w*u-v*b,-h*v),g)
 root=pose(G['maps'][0]);inroot=inverse(root)
 L=[[root]];T=set();seen=set()
 for _ in range(d):
  for g in L[-1]:
   T.update(image(g,P));seen.add(g)
  add=set()
  for x,y,k in halo(T):
   v,y=divmod(y,h);u,x=divmod(x-b*v,w)
   f=copies[x,y,k];g=compose((1,0,0,1,w*u+v*b,h*v),f)
   assert g not in seen;add.add(g)
  L.append(sorted(add))
 A=[[list(compose(inroot,g))for g in R]for R in L]
 levels=check_layers(P,A,d)
 return {'shape':sorted(P),'period':G,'sizes':levels,'layers':A}
def select(name):
 if name.startswith('P_'):
  for key,g in raw():
   if key==name:return build(polygon(key),g)|{'word':key}
 else:
  for row in public():
   if row['id']==name:return row
 raise ValueError('No such named witness or periodic word')
if __name__=='__main__':
 assert len(sys.argv)==2
 if sys.argv[1]=='all':
  for rec in public():print(json.dumps(rec,separators=(',',':')))
 else:print(json.dumps(select(sys.argv[1]),separators=(',',':')))

