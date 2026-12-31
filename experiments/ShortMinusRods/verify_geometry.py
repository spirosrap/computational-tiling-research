"""Independent exact geometry, registration relaxation and positive witnesses.
Fixed n=4/5; n=3 has its own checker. No solver or producer imports.
"""
import json
from pathlib import Path
from collections import Counter,defaultdict,deque
from itertools import combinations
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
D=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
I=(1,0,0,1,0,0)
def need(x,msg):
    if not x:raise ValueError(msg)
def add(p,q):return p[0]+q[0],p[1]+q[1]
def sub(p,q):return p[0]-q[0],p[1]-q[1]
def tri(*p):return tuple(sorted(p))
def wedge(p,j):return tri(p,add(p,D[j%6]),add(p,D[(j+1)%6]))
def hexagon(p):return {wedge(p,j) for j in range(6)}
def tile(n):
    T=set()
    for i in range(n):
        c=(2*i,-4*i); b=add(c,(2,-2))
        T |= hexagon(c)|hexagon(add(c,(2,0)))
        T |= {tri(add(c,D[j]),add(c,D[(j+1)%6]),add(c,add(D[j],D[(j+1)%6]))) for j in range(6)}
        T |= hexagon(b) if i<n-1 else {wedge(b,j) for j in (0,1,2)}
    need(len(T)==24*n-3,'Definition 3 area')
    return T
def move(g,p):
    a,b,c,d,u,v=g;x,y=p
    return a*x+b*y+u,c*x+d*y+v
def body(T,g):return {tri(*(move(g,p) for p in f)) for f in T}
def vv(T):return {p for f in T for p in f}
def read(p):
    def pairs(xs):
        o={}
        for k,v in xs:
            need(k not in o,'duplicate key');o[k]=v
        return o
    return json.loads(p.read_text(),object_pairs_hook=pairs)
def key(t):return tuple(map(sum,zip(*t)))
M={(a,b,c,d) for a,c in D for b,d in D if (a-b,c-d) in D}
need(len(M)==12,'D6')
def registration(n):
    T=tile(n);V=vv(T)
    signatures=set()
    for m in M:
        G=body(T,m+(0,0)); x,y=min(vv(G))
        signatures.add(frozenset(tri(*((u-x,v-y) for u,v in f)) for f in G))
    need(len(signatures)==12,'nontrivial translated stabilizer')
    H={wedge(p,j) for p in V for j in range(6)}-T
    slots=[(p,j) for p in sorted(V) for j in range(6) if wedge(p,j) in H]
    index={x:i for i,x in enumerate(slots)}
    inc=defaultdict(int)
    for i,(p,j) in enumerate(slots):inc[key(wedge(p,j))]|=1<<i
    Hk=set(inc);Tk={key(t) for t in T}
    patterns=set();contacts=0
    for m in M:
        oriented={key(t) for t in body(T,m+(0,0))}
        # Match every possible halo face to a face of the oriented guest.
        shifts={sub(a,b) for a in Hk for b in oriented}
        for u,v in shifts:
            if u%3 or v%3:continue
            B={add(f,(u,v)) for f in oriented}
            if not Tk.isdisjoint(B):continue
            touched=Hk&B
            need(touched,'missing incidence')
            contacts+=1;patterns.add(sum(inc[f] for f in touched))
    triples={sum(1<<index[(p,(j+k)%6)] for k in range(3)) for p,j in slots if all((p,(j+k)%6) in index for k in range(3))}
    # Relax: disregard all body overlaps apart from identical incident slots.
    # Exact cover through formal 180-degree rows is an over-approximation, not a physical packing.
    rows={(r,0) for r in patterns}|{(r,1) for r in triples}
    U=(1<<len(slots))-1
    # Sound support sieve: a chosen row must allow each other slot to be covered
    # by some disjoint row. Simultaneously delete only impossible choices.
    history=[]
    while True:
        history.append((sum(not t for r,t in rows),sum(t for r,t in rows)))
        keep=set()
        for r,t in rows:
            cover=r
            for q,k in rows:
                if not q&r:cover|=q
            if cover==U:keep.add((r,t))
        if keep==rows:break
        rows=keep
    R={i:[(r,t) for r,t in rows if (r>>i)&1] for i in range(len(slots))}
    @lru_cache(None)
    def visit(mask):
        if not mask:return (1,0)
        need(visit.cache_info().misses<100000,'unresolved local state cap')
        menus=([x for x in R[i] if x[0]&mask==x[0]] for i in range(len(slots)) if mask>>i&1)
        a=b=0
        for r,t in min(menus,key=len):
            x,y=visit(mask^r)
            if t:b+=x+y
            else:a+=x;b+=y
        return a,b
    a,b=visit(U)
    need(a>0 and b==0,'fractional cover unresolved')
    need((contacts,len(H),len(slots),len(triples))==({4:(997,101,159,64),5:(1213,123,195,78)}[n]),'geometry counts mismatch')
    print('registration',n,'contacts',contacts,'halo',len(H),'slots',len(slots),'registered patterns',len(patterns),'triples',len(triples),'sieve',history,'clean/dirty covers',a,b,'states',visit.cache_info().misses)
def witness(n,name,strict=True):
    data=read(ROOT/'witnesses'/name)
    # These numeric records are in the whitelok word frame F, not Definition 3.
    T={tri(*((x+y-2,4-y) for x,y in f)) for f in tile(n)}
    start=tuple(data['start']);v=start;path=[]
    for j in map(int,data['word']):path.append(v);v=add(v,D[j])
    E=Counter(e for f in T for e in combinations(f,2))
    need(v==start and len(set(path))==len(path) and {tuple(sorted((p,path[i-1]))) for i,p in enumerate(path)}=={e for e,k in E.items() if k==1},'word mismatch')
    need(data['depth']==5,'wrong depth')
    P=[];label=[]
    for row in data['poses']:
        need(type(row) is list and len(row)==7 and all(type(x) is int for x in row),'pose encoding')
        k,*g=row;g=tuple(g)
        need(g[:4] in M,'not isometric')
        P.append(g);label.append(k)
    need(P[0]==I and len(set(P))==len(P),'identity/repeated pose')
    B={g:body(T,g) for g in P};V={g:vv(F) for g,F in B.items()}
    A=defaultdict(set)
    for g,h in combinations(P,2):
        need(B[g].isdisjoint(B[h]),'interior overlap')
        if not V[g].isdisjoint(V[h]):A[g].add(h);A[h].add(g)
    Q=deque([I]);dist={I:0}
    while Q:
        g=Q.popleft()
        for h in A[g]:
            if h not in dist:dist[h]=dist[g]+1;Q.append(h)
    need(len(dist)==len(P) and [dist[g] for g in P]==label and max(label)==5,'closed-contact depths')
    U=set();old=set();diag=[]
    for i in range(6):
        for g in P:
            if dist[g]==i:U|=B[g]
        inc=Counter(p for f in U for p in f)
        need(all(inc[p]==6 for p in old),'unfilled old vertex')
        old=set(inc)
        e=Counter(x for f in U for x in combinations(f,2))
        rim=[x for x,k in e.items() if k==1];degs=Counter(p for x in rim for p in x)
        chi=len(inc)-len(e)+len(U)
        if strict:
            need(chi==1 and all(k==2 for k in degs.values()),'not disk')
            adj=defaultdict(set)
            for p,q in rim:adj[p].add(q);adj[q].add(p)
            seen=set();stack=[next(iter(adj))]
            while stack:
                p=stack.pop()
                if p not in seen:seen.add(p);stack.extend(adj[p]-seen)
            need(len(seen)==len(adj),'multiple boundary cycles')
        diag.append((chi,sum(k!=2 for k in degs.values())))
    print('witness',n,name,len(P),sorted(Counter(label).items()),'prefix topology',diag)
    return diag
if __name__=='__main__':
    for n in (4,5):registration(n)
    witness(4,'n4-a.json');witness(4,'n4-b.json');witness(5,'n5.json')
    witness(4,'n4-weak.json',False)
    try:witness(4,'n4-weak.json')
    except ValueError as e:need(str(e)=='not disk','unexpected control failure');print('REJECT weak control in strict mode')
    else:raise ValueError('accepted weak control as strict')
    # Fractionally shifted row rhombi enclose an entire root: fan alone cannot force phase.
    boxes=[(-2,0),(0,0),(2,0),(-1,2),(1,2),(-1,-2),(1,-2)]
    cells=[{(x+i,y+j) for i in (0,1) for j in (0,1)} for x,y in boxes]
    need(len(set().union(*cells))==28 and {(i,j) for i in range(-1,3) for j in range(-1,3)}<=set().union(*cells),'rhombus control')
    print('PASS half-grid rhombus surround control (doubled axial units)')
