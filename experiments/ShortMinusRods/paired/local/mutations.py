"""Local adversarial tests. Only in-memory copies are altered."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("independent_fan",here/"fan.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
proofs = json.loads((here/"deletions.json").read_text(),object_pairs_hook=f.unique)


def reject(label,run,expected):
    try:
        run()
    except ValueError as e:
        if str(e) not in expected:
            raise
        print("REJECT", label, "-", str(e))
    else:
        raise RuntimeError("accepted " + label)


def test(n):
    print("n",n)
    data = proofs[str(n)]
    a,b = data['single'],data['pair']
    T = f.shape(n)
    J = (1,1,0,-1,4*n-2,4-8*n)
    R = f.shift((-2,-2))
    A = f.Instance(T,T,True)
    B = f.Instance(T,T+f.image(T,J),False)
    live = A.replay(a['full'],[])
    base = B.replay(b['full'],[])
    print("OPEN single / pair",len(live),len(base))
    fail = ['false or vacuous support deletion']
    omit = deepcopy(data)
    del omit['pair']['10']
    reject("one row case missing",lambda:f.verify_one(n,omit),['object fields or case set'])
    bad = deepcopy(a['full'])
    del bad['erase'][-1]
    reject("last deletion omitted",lambda:A.replay(bad,[]),['unfinished deletion trace'])
    bad = deepcopy(a['full'])
    first = next(k for k,(i,h) in enumerate(bad['erase']) if i>=A.real)
    del bad['erase'][first]
    reject("formal guest deletion omitted",lambda:A.replay(bad,[]),fail+['unfinished deletion trace'])
    bad = deepcopy(a['full'])
    bad['erase'].insert(0,bad['erase'][0])
    reject("duplicate deletion",lambda:A.replay(bad,[]),['missing or repeated alternative'])
    bad = deepcopy(a['full'])
    i = A.names.index(J)
    bad['erase'].insert(0,[i,min(A.takes[i])])
    reject("same mate disallowed as own support",lambda:A.replay(bad,[]),fail)
    bad = deepcopy(a['full'])
    bad['erase'][0][1] = -1
    reject("negative demand index",lambda:A.replay(bad,[]),['bad support index'])
    bad = deepcopy(a['full'])
    bad['erase'][0][0] = False
    reject("boolean alternative index",lambda:A.replay(bad,[]),['missing or repeated alternative'])
    bad = deepcopy(a['full'])
    bad['empty'] = 0
    reject("claim open full case empty",lambda:A.replay(bad,[]),['unrestricted control must stay open'])
    bad = deepcopy(a['withoutMate'])
    bad['empty'] = None
    reject("open omission as contradiction",lambda:A.replay(bad,[J]),
           ['omission needs a genuinely empty clause'])
    reject("mate retained in omission",lambda:A.replay(a['withoutMate'],[]),fail)
    reject("one of the two row omissions retained",lambda:B.replay(b['00'],[R]),fail)
    # Deliberately weaken overlap testing to conflicts at the requested sites only.
    B.compatible = lambda i,j: i==j or B.takes[i].isdisjoint(B.takes[j])
    reject("ignore overlap away from demands",lambda:B.replay(b['full'],[]),fail)
    # Ignore formal exclusions only, allowing a straight guest to share a slot.
    A.compatible = lambda i,j: i==j or A.body[i].isdisjoint(A.body[j])
    reject("ignore conflict with formal guest",lambda:A.replay(a['full'],[]),fail)


if __name__=='__main__':
    reject("duplicate object key",lambda:json.loads('{"x":1,"x":2}',object_pairs_hook=f.unique),
           ['duplicate JSON key'])
    for n in (4,5,6):
        test(n)
