"""Check the remaining cases by fresh half-grid enumeration, joint consistency and local certificates."""
from data import *
from third import *
from holes import *
def checkstandalone(P,kind,tally):
 if kind=='10-103':
  d=read(OUT/'ten.json');T=body(d['shape']);to_frame(P,T)
  z=check_layers(T,d['layers'],4,outer=True)
  X=set().union(*(image(pose(g),T) for H in d['layers'] for g in H))
  assert d['holes']==holes(X)
  assert sorted(map(len,d['holes']))==[1]*6+[2]
  assert z==[1,6,13,21,30]
  return (3,4),[z]
 if kind=='20-261':
  d=read(OUT/'control-20-261.json');T=body(d['shape']);to_frame(P,T)
  return (4,4),[check_layers(T,d['layers'],4)]
 assert kind=='20-15'
 levels=[]
 for name in ('seed3','alternate3'):
  d=read(OUT/(name+'.json'));T=body(d['shape']);to_frame(P,T)
  levels.append(check_layers(T,d['layers'],3))
 assert levels==[[1,6,12,20],[1,5,12,20]]
 return (3,3),levels
def checkone(row,k,P,exe,d,extra,stats,cut,label):
 assert trace(P)==k
 disk(P)
 A=Lift(P,run(exe,row));L=A.verify(d,stats)
 assert set(d)-{'bodies','counts','higher','odd_stars','B2_sha256'}<={'third'}
 # Find a lower certificate or check the whole tree of impossibility.
 size=[];pair=None
 if len(L)==1 or not L[1]:
  assert not L[-1] and 'third'not in d
 elif 'third'in d:
  box=d['third'];outcome=verifythird(A,L,box,stats)
  if outcome=='strict':pair=(3,3);size=[list(map(len,box['strict']))]
  if outcome=='outer only':pair=(2,3);size=[list(map(len,box['outer']))]
 else:
  pair,size=checkstandalone(P,label,stats)
 # A K4 slot requires a separate obstruction or a fourth lower
 # certificate and a higher exclusion. None relies on a fixed-point guess.
 if len(L)>2 and L[2]:
  assert not A.odd and pair is not None
  if pair==(4,4):
   assert len(L)==4 and not L[3]
  else:
   if pair==(3,4):
    assert len(L)==4 and not L[3]
    checker=verify_closed
   else:
    assert pair==(3,3)
    checker=verify_motif
   G=extra.pop(k)
   assert set(G)=={'groups','per_root'}
   B=Dead(A,G['groups'],checker)
   N=B.close(L);assert N==G['per_root']
   cut[k]=[len(G['groups']),*map(sum,zip(*(r[1:]for r in N)))]
 else:assert pair in (None,(2,3),(3,3))
 if L[-1]:
  assert label=='20-15' and k in cut and pair==(3,3)
 return pair,size
def special(exe):
 C=read_catalog()
 rows=(OUT/'high.txt').read_text().splitlines(keepends=True)
 assert len(rows)==len(set(rows))==109
 with gzip.open(OUT/'special.jsonl.gz','rt')as f:
  D=dict(map(json.loads,f))
 assert len(D)==109
 extra=read(OUT/'fourth.json');assert len(extra)==8
 observed={};classify=Counter();stats=Counter();cut={};brief=[]
 for row in rows:
  k,P=unpack(row);d=D.pop(k)
  label=C.get(k,[''])[0]
  pair,levels=checkone(row,k,P,exe,d,extra,stats,cut,label)
  classify['stable'if d['counts'][-1]else str(len(d['counts'])+1)]+=1
  if pair is not None:
   # Geometry and measures are verified before the external answer comparison.
   tag,a,b,source=C[k]
   g=to_frame(published(source),P)
   assert [a,b]==list(pair)
   assert tag not in observed
   observed[tag]=[k,a,b,levels,list(g)]
   print('PASS',tag,k,a,b,levels,cut.get(k,[]),flush=True)
  brief.append([k,len(P),d['counts'],len(d['odd_stars']),label,cut.get(k,[])])
  purge()
 assert not D and not extra and len(observed)==len(C)==18
 assert len(cut)==8 and sum(classify.values())==109
 print('PASS',len(rows),'special cases',dict(sorted(classify.items())),'and all 18 third-or-higher records')
 return dict(terminal=classify,trees=stats,positive=observed,ledger=brief)
if __name__=='__main__':
 assert len(sys.argv)==3
 summary=special(sys.argv[1])
 Path(sys.argv[2]).write_text(json.dumps(summary,sort_keys=True,separators=(',',':'))+'\n')

