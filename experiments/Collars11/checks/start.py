"""Generate all continuation clauses and independently compare full junction words."""
import sys
from pathlib import Path
from itertools import combinations
import ports,circles
def write(U,path):
 pairs={q:i for i,q in enumerate(combinations(range(11),2))}
 ids={p:i+110 for i,p in enumerate(sorted(U))}
 assert len(pairs)==55
 with path.open('w')as f:
  print(len(U),*(ids[ports.terminal(3,i)] for i in range(11)),file=f)
  for p in ids:
   i,j=sorted((p[1]//4,p[3]//4))
   print(len(U[p]),file=f)
   for d,m,R,z in U[p]:
    row=[ids[g]for g in R]
    if d is not None:
     if i==j:assert not d
     else:row.append(pairs[i,j]+55*bool(d))
    print(len(row),*row,file=f)
def run(out):
 U=ports.rules(3)
 V=circles.simplify(circles.records())
 circles.compare(V)
 assert len(V)==7266 and sum(map(len,V.values()))==95723
 assert len(U)==5209 and sum(map(len,U.values()))==72501
 write(U,out/'circuit')
 print('PASS clauses',len(U),sum(map(len,U.values())))
if __name__=='__main__':run(Path(sys.argv[1]))
