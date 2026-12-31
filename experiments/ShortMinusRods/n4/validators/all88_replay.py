"""Stand-alone geometric replay of the NEW tape. Reads ONLY all88.jsonl.
Construct T from Benyovszky Definition 3, put it in the candidate frame,
recompute every primitive neighbor, complete star and branch in world coordinates.
The unrestricted implication additionally requires the registration proof.
"""
from pathlib import Path
from itertools import combinations
from functools import lru_cache
from collections import Counter
from hashlib import sha256
import json
def require(ok,reason):
    if not ok:raise ValueError(reason)
D=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
def plus(p,q):return p[0]+q[0],p[1]+q[1]
def minus(p,q):return p[0]-q[0],p[1]-q[1]
def polygon():
    tris=[]
    for k in range(4):
        for role,p in enumerate(((2*k,-4*k),(2*k+2,-4*k),(2*k+2,-4*k-2))):
            for j,u in enumerate(D):
                v=D[(j+1)%6]
                if k==3 and role==2 and j>=3:continue
                tris.append([p,plus(p,u),plus(p,v)])
                if role==0:tris.append([plus(p,u),plus(p,v),plus(plus(p,u),v)])
    return [[(x+y-2,4-y) for x,y in tri] for tri in tris]
T=polygon()
def key(t):return tuple(map(sum,zip(*t)))  # tripled centroid
F=set(map(key,T))
E=Counter(tuple(sorted(e)) for t in T for e in combinations(t,2))
rim={p for e,n in E.items() if n==1 for p in e}
H={key([p,plus(p,d),plus(p,e)]) for p in rim for d,e in zip(D,D[1:]+D[:1])}-F
require((len(F),len(rim),len(H))==(93,51,101),'shape')
def lin(i,p):
    x,y=p
    if i>=6:x,y=y,x
    for _ in range(i%6):x,y=-y,x+y
    return x,y
rot=[{lin(i,f) for f in F} for i in range(12)]
require(len({frozenset(minus(u,min(s)) for u in s) for s in rot})==12,'stabilizer')
@lru_cache(None)
def tiles(p):
    i,x,y=p
    return frozenset((a+3*x,b+3*y) for a,b in rot[i])
def product(g,p):
    i,x,y=g;j,a,b=p
    k=(i+(-j if i>=6 else j))%6+6*((i>=6)!=(j>=6))
    u,v=lin(i,(a,b))
    return (k,x+u,y+v)
def local():
    touching=set()
    for i in range(12):
        for x,y in {minus(a,lin(i,b)) for a in rim for b in rim}:
            p=(i,x,y)
            if F.isdisjoint(tiles(p)):
                require(H & tiles(p),'empty incidence')
                touching.add(p)
    by={f:sorted(p for p in touching if f in tiles(p)) for f in H}
    order=sorted(H,key=lambda f:(len(by[f]),f))
    answers=[]
    def expand(cover,selected):
        h=next((f for f in order if f not in cover),None)
        if h is None:
            answers.append(tuple(sorted(selected)));return
        for p in by[h]:
            if tiles(p).isdisjoint(cover):
                expand(cover|tiles(p),selected+[p])
    expand(F,[])
    require(len(answers)==len(set(answers)),'duplicate star')
    print('Definition 3 rebuilt',len(touching),'poses',len(answers),'stars')
    return sorted(answers)
stars=local()
allids=set(range(len(stars)))
guests={g for s in stars for g in s}
def verify(tape):
    root=(0,0,0)
    calls=0;nodes=Counter();leaf=Counter();tested=0;reuse=0
    occupied=set(F)
    def visit(world,sealed):
        nonlocal calls,tested,reuse
        require(calls<len(tape),'truncated')
        rec=tape[calls];calls+=1
        require(type(rec) is list and len(rec)==5 and all(type(x) is int for x in rec[:4]),'encoding')
        i,x,y,r,mask=rec;c=(i,x,y)
        require(c not in sealed and r>0 and world.get(c)==r,'obligation')
        # No support masks, no adjacency shortcut or incremental menu.
        allowed=set()
        for g in guests:
            q=product(c,g)
            if q in world or occupied.isdisjoint(tiles(q)):allowed.add(g)
        options=[s for s,st in enumerate(stars) if allowed.issuperset(st)]
        tested+=len(stars)
        require(format(sum(1<<s for s in options),'x')==mask,'inexact menu')
        nodes[len(options)]+=1
        if not options:
            leaf[r]+=1;return
        require(r==max(world[p] for p in world if p not in sealed),'not maximal expansion')
        for s in reversed(options):
            w=dict(world);added=[]
            for g in stars[s]:
                q=product(c,g)
                if q in w:
                    require(w[q]>=r-1,'weakened radius')
                    reuse+=1;continue
                require(occupied.isdisjoint(tiles(q)),'overlap')
                w[q]=r-1;occupied.update(tiles(q));added.append(q)
            visit(w,sealed|{c})
            for q in added:occupied.difference_update(tiles(q))
    visit({root:6},set())
    require(calls==len(tape) and occupied==F,'trailing or bad restoration')
    require(sum(n*k for k,n in nodes.items())==calls-1,'branch count')
    print('rows',calls,'exact menus tested against',tested,'star choices, reuse',reuse)
    print('arity',sorted(nodes.items()),'dead by r',sorted(leaf.items()))
raw=(Path(__file__).resolve().parents[1]/'evidence/all88.jsonl').read_bytes()
print('input',sha256(raw).hexdigest())
tape=[json.loads(row) for row in raw.splitlines()]
verify(tape)
def reject(label,rows,why):
    try:verify(rows)
    except ValueError as e:
        require(str(e)==why,'wrong rejection')
        print('REJECT',label,why)
    else:raise ValueError('accepted corrupt tree')
reject('empty root',[tape[0][:4]+['0']],'inexact menu')
reject('drop first branch and repair mask',[tape[0][:4]+[format((1<<(len(stars)-1))-1,'x')]]+tape[2:],'inexact menu')
reject('end after first leaf',tape[:2],'truncated')
reject('dead center radius 0',[tape[0],tape[1][:3]+[0,'0']]+tape[2:],'obligation')
print('Verified no registered six without a disk test or any S_r filtering')
