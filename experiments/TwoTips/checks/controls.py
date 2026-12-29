"""Adversarially modify accepted evidence in memory. No mutation of release files."""
import copy
from complete import *
from third import small
from snap import seed_test,arithmetic,shrink
def required_failure(name,fn):
 try:fn()
 except (AssertionError,KeyError,ValueError):failures.append(name);return
 raise AssertionError('accepted corruption: '+name)
def smoke(build):
 lines=Path('inputs/tests.txt').read_text().splitlines(keepends=True)
 def probe(exe,source,answers):
  z=subprocess.run([str((build/exe).resolve())],input=''.join(source),text=True,capture_output=True,check=True)
  assert z.stdout.splitlines()==['_'.join(x.split()[:2])+' '+y for x,y in zip(source,answers,strict=True)]
 probe('support',lines+['M 0 1 2 1 1\n'],['0 627','0 44165','1 4365','1 41164','1 139'])
 probe('quickangles',lines[1:3],['409 0 0','445 14 14 7 5 5'])
 probe('halves',lines[1:3],['817 0 0','887 14 14'])
 return lines
def test(build):
 lines=smoke(build)
 k,P=decode(lines[-1])
 with gzip.open('results/periods.jsonl.gz','rt')as f:
  d=next(d for u,d in map(json.loads,f) if u==k)
 check_period(P,d)
 required_failure('wrong period index',lambda:check_period(P,d|{'hnf':[1,0,1]}))
 required_failure('duplicated representative',lambda:check_period(P,d|{'maps':d['maps'][:1]*2}))
 required_failure('uncovered residues',lambda:check_period(P,d|{'maps':d['maps'][1:]}))
 required_failure('improper motion',lambda:pose((1,2,0,1,0,0)))
 required_failure('nonintegral translation',lambda:pose((1,0,0,1,2.0,0)))
 required_failure('boolean entry',lambda:pose((1,0,0,1,False,0)))
 required_failure('odd minimizer',lambda:shrink((1,0,0,1,1,0)))
 required_failure('impossible angular levels',lambda:angular('T_0014 800 11 5 6'))
 required_failure('wrong span',lambda:decode(lines[1].replace(' 33 28 ',' 33 27 ')))
 required_failure('missing triangle',lambda:decode(lines[0].rsplit(' ',1)[0]))
 one=body([[0,0,0]])
 required_failure('unbounded void',lambda:small(one,(2,2,0),10))
 required_failure('covered void seed',lambda:small(one,(0,0,0),10))
 required_failure('forced tiler exclusion',lambda:verify_motif(scale(one),1,[I]))
 J=data('results/joint.jsonl.gz');E=data('results/third.jsonl.gz')
 key,P=decode(lines[2]);A=Lift(P,run(build/'halves',lines[2]));D=J[key]
 L=A.verify(D,Counter())
 assert verifythird(A,L,E[key],Counter())=='strict'
 def forged(name,edit):
  obj=copy.deepcopy(D);edit(obj)
  required_failure(name,lambda:A.verify(obj,Counter()))
 forged('deleted K3 survivor',lambda d:d['higher'][0].pop())
 forged('wrong odd flag',lambda d:d['odd_stars'].append(0))
 forged('falsified star digest',lambda d:d.update(B2_sha256='0'*64))
 forged('missing displacement',lambda d:d['bodies'].pop())
 forged('altered root count',lambda d:d['counts'].__setitem__(0,0))
 layers=copy.deepcopy(E[key]['strict'])
 layers[-1].pop()
 required_failure('removed a point or side contact',lambda:check_layers(A.P,layers,3))
 layers=copy.deepcopy(E[key]['strict']);layers[2].append(layers[2][0])
 required_failure('duplicate body',lambda:check_layers(A.P,layers,3))
 x=next(s for s in open('results/high.txt')if ' 011232334031313331333 'in s)
 key,P=decode(x);U=Lift(P,run(build/'halves',x));D=J[key];L=U.verify(D,Counter())
 assert verifythird(U,L,E[key],Counter())=='outer only'
 bad=copy.deepcopy(E[key]);bad['cuts'].pop()
 required_failure('lost a whole two-layer prefix',lambda:verifythird(U,L,bad,Counter()))
 required_failure('false disk',lambda:check_layers(U.P,E[key]['outer'],3))
 bad=copy.deepcopy(E[key]);bad['cuts'][0][-1][-1].pop()
 required_failure('deleted a possible cover',lambda:verifythird(U,L,bad,Counter()))
 motions=copy.deepcopy(read('results/fourth.json')['T_112334123233']['groups'][0][1])
 required_failure('motif with overlapping fixed bodies',lambda:verify_motif(U.P,1,[I,I]))
 required_failure('empty demand',lambda:verify_motif(U.P,0,motions))
 print('PASS',len(failures),'corruptions rejected, positive/negative C++ controls and a false stable inference tested')
failures=[]
if __name__=='__main__':test(Path(sys.argv[1]))
