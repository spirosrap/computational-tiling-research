"""One-off rational evaluation. Emits all layer motions in the A-start frame."""
from algebra import *
from fractions import Fraction as Q
def expansion(T,C,B):
 X=[t.dot(f,C)for f in T['x']]
 U,V=X[:2],X[2:4]
 def map_at(j,i,k):
  base=X[4+2*j:6+2*j]
  return [*T['r'][j],*map(str,t.add(base,t.add(t.smul(i,U),t.smul(k,V))))]
 A=[[map_at(*rec)for rec in row]for row in B]
 return dict(periods=[list(map(str,p))for p in (U,V)],representatives=[map_at(j,0,0)for j in range(len(T['r']))],layers=A)
def answer(C):
 if len(C)!=13 or min(C)<=0 or t.polygon(C)[-1]!=(0,0):raise ValueError("Positive closed list of 13 lengths required")
 try:t.simple(C)
 except AssertionError as exc:raise ValueError('Boundary fails simplicity')from exc
 e=equality(C);out=dict(lengths=list(map(str,C)),distinct=size(e),equalities=named(e))
 L=load('models.json')

 C0=checked()
 ids=classify(C,C0)
 out['subspaces']=ids
 matches=[j for j,Z in enumerate(L,1)if in_model(C,Z)]
 assert bool(ids)==bool(matches)
 if not ids:
  def mismatch(E):
   for f in E:
    if t.dot(f,C):return list(f)
   raise AssertionError
  origin=scaleq(C,t.L)
  upper=3 if origin else 2
  return dict(out,result='no plane tiling',original_up_to_scale=origin,
              Hc_upper=upper,Hh_upper=upper,
              failed_linear_rows=[mismatch(E)for E,*_ in C0.values()])
 j=matches[0];Z=L[j-1]
 T=Z['model'];s=t.lcm(*(v.denominator for v in C))
 v,w,err=t.values(T,[int(x*s) for x in C])
 assert min(w)>0 and not any(v)and err==0
 return dict(out,result='periodic',applicable_models=matches,model=j,**expansion(T,C,Z['balls']))
if __name__=='__main__':
 try:print(json.dumps(answer([Q(x)for x in sys.argv[1:]]),indent=1))
 except (ValueError,ZeroDivisionError)as exc:raise SystemExit(str(exc))
