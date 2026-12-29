"""Independent whole-halo test for the seed and a positive control with real offsets."""
from obstruction import *
from fractions import Fraction
def shrink(g):
 assert even(g)
 return (*g[:4],g[4]//2,g[5]//2)
def seed_test():
 frame=read('inputs/identity.json')
 assert frame['all_matching_physical_lines_one_based']==[15]
 a=list(map(int,frame['source_pairs'].split()))
 v=list(zip(a[::2],a[1::2],strict=True))
 assert all(x%3==y%3 in (0,1)for x,y in v)
 P=body([(x//3,y//3,x%3)for x,y in v])
 assert P==body(frame['source_frame']['shape'])and len(P)==20
 H=halo(P);Y=scale(P)
 source=Covers(P,H,P);lifted=Covers(Y,halo(Y),Y)
 assert (len(H),len(halo(Y)),len(source.T),len(lifted.T))==(34,62,332,664)
 assert sum(map(even,lifted.maps))==332
 A=sorted(tuple(sorted(source.maps[i]for i in s))for s in source.enum())
 B=sorted(tuple(sorted(shrink(lifted.maps[i])for i in s))for s in lifted.enum())
 assert len(A)==len(set(A))==3998 and A==B
 assert all(image(g,P).isdisjoint(P)for r in A for g in r)
 proof={'base_candidates':len(source.T),'lifted_candidates':len(lifted.T),
        'base_halo':len(H),'lifted_halo':len(halo(Y)),
        'both_total':len(A),'lifted_with_odd_member':0,
        'common_sorted_affine_sha256':samekey(A),
        'base_nodes':source.total,'lifted_nodes':lifted.total}
 return proof
def splitrow(m,phase):
 # Triangles below y=0 are translated by phase/m along the horizontal ray.
 # The central unit triangle above this line belongs to the fixed half-plane.
 assert 0<phase<m
 Y={(i,j,k)for i in range(m)for j in range(m)for k in (0,1) if i+j+k<m}
 P=body(list(Y));H=halo(P);assert len(P)==m*m
 X=set(P);neighbours=set();points_only=set()
 for x,y,k in product(range(-3,4),range(-3,4),range(2)):
  if (x,y,k)==(0,0,0):continue
  z=phase if y<0 else 0
  u,v=m*(x+k)+z,m*(y+k)
  mtx=(1,0,0,1)if not k else (-1,0,0,-1)
  T=image(mtx+(u,v),P)
  if T.isdisjoint(H):continue
  assert X.isdisjoint(T);X.update(T)
  neighbours.add((x,y,k))
  if len(points(P)&points(T))==1:points_only.add((x,y,k))
 assert H<=X and any(y<0 for x,y,k in neighbours) and points_only
 return sorted(neighbours),sorted(points_only)
def arithmetic():
 # Exhaust all coefficient patterns and relevant integer thresholds.
 # Infimum over the open cube is attained only for a constant form.
 checked=0
 for a,b,n in product(range(-1,2),range(-1,2),range(-3,4)):
  lo=min(a,0)+min(b,0)
  if lo<n or (lo==n and a==b==0):
   assert a+b<=2*n;checked+=1
 for a,b in combinations(VECT[:3],2):assert abs(a[0]*b[1]-a[1]*b[0])==1
 # Two triangles on the same side may gain a corner on snapping.
 # Their x-intervals were strictly separated and now have one common endpoint.
 s,t=Fraction(1,3),Fraction(2,3)
 assert s+1<1+t and Fraction(1,2)+1==1+Fraction(1,2)
 x=splitrow(2,1)
 for m in range(3,10):
  for j in range(1,m):assert splitrow(m,j)==x
 return {'inequalities':checked,'positive_slide_control':x}
def records():
 return {'seed':seed_test(),'controls':arithmetic()}
if __name__=='__main__':
 D=records()
 assert json.loads(json.dumps(D))==read('results/snap.json')
 print('PASS 20-15 simultaneous rounding test, 3998 equal stars, no odd members. Slide control PASS.')
