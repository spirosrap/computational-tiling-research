"""Standalone upper and lower bound for the undecagon with 20 triangles."""
from data import *
from joint import *
sys.path.insert(0,str(BASE/'Pockets11'/'checks'))
import replay as measures
def check(exe):
 row,line,d=read(OUT/'seed.json')
 label,a,b,pairs=row
 assert [label,a,b]==['20-261',4,4]
 k,P=unpack(line)
 assert trace(P)==k=='P_4121233323213323' and len(P)==20
 S=published(pairs);to_frame(P,S)
 W=read(OUT/'control-20-261.json');T=body(W['shape'])
 assert S==T
 U=measures.cells((1,2,2,1,1,2,2,1,1,2,1))
 assert image((0,-1,-1,0,-1,0),U)==S and image((0,-1,-1,0,0,-1),S)==U
 assert check_layers(T,W['layers'],4)==[1,5,12,19,27]
 A=Lift(P,run(exe,line));A.verify(d,Counter())
 assert not A.odd and d['counts']==[656,112,19,0]
 print('PASS 20-261, strict 1 5 12 19 27, surviving K2 through K5',d['counts'])
 from copy import deepcopy
 count=0
 for layer in range(1,5):
  bad=deepcopy(W['layers']);del bad[layer][0]
  try:check_layers(T,bad,4)
  except AssertionError:count+=1
  else:raise ValueError('incomplete chain accepted')
 for v in ['odd_stars','bodies','B2_sha256','higher','counts']:
  bad=deepcopy(d)
  if v=='odd_stars':bad[v]=[0]
  elif v=='higher':bad[v][0].pop()
  else:bad[v]=bad[v][1:]
  try:A.verify(bad,Counter())
  except AssertionError:count+=1
  else:raise ValueError('altered data accepted')
 assert count==9
 print('PASS 9 seed controls')
if __name__=='__main__':check(sys.argv[1])
