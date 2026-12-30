"""Subdivide the complete remaining rays by two constructions. Use whole-region tests only."""
from lines import cells,valid
import sys,json,subprocess
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Pockets11'/'checks'))
from projection import X,Y,Stars
def read(name):
 return [json.loads(s)for s in (base/'results'/name).read_text().splitlines()]
def pieces():
 ends=read('open.jsonl')
 A=[];seen=set()
 for i,(p,q,o,U,H)in enumerate(ends):
  R=tuple(map(tuple,U))
  for C in cells(R):
   assert valid(p,C)
   if C in seen:continue
   seen.add(C);A.append((i,p,C))
 assert len(A)==39 and json.loads(json.dumps(A))==read('cases.jsonl')
 assert {C for j,p,C in A if j in (2,7,8)}=={(X(1,1),),(X(1,0),X(1,1)),(X(0,1),X(1,1))}
 assert tuple(map(tuple,ends[3][3]))==(Y(1,0),Y(1,1))
 print('PASS 13 residual cones, 39 open intervals and rays together')
 return A
def finish(exe):
 A=pieces()
 lines=[]
 for i,(j,p,C)in enumerate(A):
  lines.append(' '.join(map(str,[i,len(C),*(x for r in C for x in r)])))
 proc=subprocess.run([exe],text=True,input='\n'.join(lines)+'\n',check=True,capture_output=True)
 rows=[list(map(int,s.split()))for s in proc.stdout.splitlines()]
 assert len(rows)==len(A)
 saved=read('decisions.jsonl')
 assert [(i,n,d,r)for i,n,d,r,x,y in rows]==list(map(tuple,saved))
 for i,((j,p,C),(index,n,d,raw,x,y))in enumerate(zip(A,rows,strict=True)):
  assert i==index and len(C)==n and d in (2,3,4)and raw>0
  if j in (2,7,8):
   assert d==4 and raw==276
   continue
  if j==3:
   assert d==4
   S=Stars(C if len(C)==2 else C*2)
   z=S.run();S.clear()
   print('PASS Y',i,z)
   assert z[0]==raw and z[-3:]==[[],[],[]]
  else:assert d<=3
 print('PASS slab and mesh projection, initial failures',sorted(Counter(r[2]for r in rows).items()),'and all seven Y eliminations')
if __name__=='__main__':finish(sys.argv[1])
