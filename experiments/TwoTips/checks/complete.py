"""One pass through every escalated case. All stages use their freshly reconstructed inputs."""
from fourth import *
from third import verifythird
def free(P):return min(tuple(sorted(norm(image(m+(0,0),P))))for m in M)
def data(path):
 with gzip.open(path,'rt')as f:
  D={}
  for k,d in map(json.loads,f):
   assert k not in D;D[k]=d
  return D
def verifyall(exe):
 F=read('inputs/frame.json')
 names={free(body(d['shape'])):d for d in F}
 assert len(names)==len(F)==43
 matches={};cuts=read('results/fourth.json');assert len(cuts)==4
 layers=data('results/third.jsonl.gz');assert len(layers)==157
 states=Counter();stages=Counter();tally=Counter();trees=Counter();seen=set()
 rows=[];odd=Counter()
 with open('results/high.txt')as lines,gzip.open('results/joint.jsonl.gz','rt')as ledger:
  for line,(key,D)in zip(lines,map(json.loads,ledger),strict=True):
   k,P=decode(line);assert k==key and k not in seen;seen.add(k)
   A=Lift(P,run(exe,line));L=A.verify(D,tally)
   stages[len(L)+1]+=1
   if len(L)>3:checkfour(A,L,cuts.pop(k))
   if L[1]:
    flag=verifythird(A,L,layers.pop(k),trees)
    if A.odd:
     count=0
     for i in inds(L[1]):
      for z,W in A.extend(i,L[0]):
       assert all(map(even,W.values()));count+=1
     odd[k]=count
   else:flag='failed at K3'
   states[flag]+=1
   ctl=names.get(free(P))
   if ctl:
    assert flag=='strict' and (ctl['Hc'],ctl['Hh'])==(3,3)
    matches[k]=ctl['id']
   rows.append([k,len(P),line.split()[3],str(D['counts']).replace(' ',''),flag,matches.get(k,'')])
   del A;purge()
 assert not layers and not cuts and len(seen)==237
 assert stages==Counter({3:80,4:153,5:2,6:2})
 assert tally==Counter({'fifth roots':5,'second':19})
 assert states==Counter({'strict':42,'outer only':41,'no third':74,'failed at K3':80})
 assert len(matches)==15 and sorted(odd.values())==[15,536,2051]
 assert read('results/summary.json')=={'third':dict(states),'cuts':dict(trees),'pinned':matches,'with_odd_K2':dict(odd)}
 text='key\tarea\tspan\tK2 onward\tthird corona\tframe ID\n'+''.join('\t'.join(map(str,row))+'\n'for row in rows)
 assert text==Path('results/high.tsv').read_text()
 print('PASS 237 cases',dict(states),'15 matching controls. Joint first zeros',dict(stages))
 print('PASS fifth tests',dict(tally),'all blocked before layer three.')
 print('PASS third-layer obstructions',dict(trees),'all-even prefixes in mixed cases',dict(odd))
if __name__=='__main__':verifyall(sys.argv[1])
