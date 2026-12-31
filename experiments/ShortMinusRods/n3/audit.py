"""Fixed length three audit; no generator imports or external code."""
import json
from collections import Counter,defaultdict,deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(x,msg):
    if not x:raise ValueError(msg)
def pairs(xs):
    d={}
    for k,v in xs:
        need(k not in d,'duplicate JSON key')
        d[k]=v
    return d
def read(n):
    return json.loads((ROOT/'inputs'/f'{n}.json').read_text(),object_pairs_hook=pairs)
D=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
I=(0,0,0)
def add(p,q):return p[0]+q[0],p[1]+q[1]
def sub(p,q):return p[0]-q[0],p[1]-q[1]
def face(*v):return tuple(sorted(v))
def wedge(p,j):return face(p,add(p,D[j%6]),add(p,D[(j+1)%6]))
def hexagon(p):return {wedge(p,j) for j in range(6)}
T=set()
for i in range(3):
    c=(2*i,-4*i);b=add(c,(2,-2))
    T|=hexagon(c)|hexagon(add(c,(2,0)))
    T|={face(add(c,D[j]),add(c,D[(j+1)%6]),add(c,add(D[j],D[(j+1)%6]))) for j in range(6)}
    T|=hexagon(b) if i<2 else {wedge(b,j) for j in (0,1,2)}
need(len(T)==69,'area')
geo=read('geometry');need(T=={face(*map(tuple,t)) for t in geo['faces']},'Definition3 face set mismatch')
V={v for f in T for v in f}
E=Counter(e for f in T for e in combinations(f,2))
boundary={e for e,z in E.items() if z==1}
rim={p for e in boundary for p in e}
need(len(boundary)==len(rim)==39 and len(V)==55,'rim')
W='540543540543540510012312012312012313343'
v=(-8,13);path=[]
for j in map(int,W):
    x,y=v;path.append((x+y-2,4-y));v=add(v,D[j])
need(v==(-8,13) and len(set(path))==39 and {tuple(sorted((p,path[i-1]))) for i,p in enumerate(path)}==boundary,'exact word edges')
links={p:{j for j in range(6) if wedge(p,j) in T} for p in V}
need(all(len(J)==6 or sum((i-1)%6 not in J for i in J)==1 for J in links.values()),'link')
need(sum(len(J)==3 for p,J in links.items())==2,'flat subdivisions')
print('Def3 exact 69 faces, 55 vertices, 39 boundary edges; whitelok word exactly matches')
H={wedge(v,j) for v in V for j in range(6)}-T
slots=[(v,j) for v in sorted(V) for j in range(6) if wedge(v,j) in H]
need(len(slots)==123 and len(H)==79,'halo')
def lin(k,p):
    x,y=p;a=D[k%6];b=D[(k+(1 if k<6 else -1))%6]
    return x*a[0]+y*b[0],x*a[1]+y*b[1]
def point(g,p):return add(lin(g[0],p),g[1:])
@lru_cache(None)
def body(g):return frozenset(face(*(point(g,p) for p in f)) for f in T)
@lru_cache(None)
def verts(g):return frozenset(point(g,p) for p in V)
M={ (lin(k,(1,0)),lin(k,(0,1))):k for k in range(12)}
def prod(g,h):return M[(lin(g[0],lin(h[0],(1,0))),lin(g[0],lin(h[0],(0,1))))],*point(g,h[1:])
def key(f):return tuple(map(sum,zip(*f)))
need(len({frozenset(sub(p,min(verts((k,0,0)))) for p in verts((k,0,0))) for k in range(12)})==12,'symmetries')
# Every disjoint touching mesh guest owns a halo face, so exact centroid alignment
# with all oriented faces suffices; no bounding box or local producer lists.
contacts=set()
keys={key(f) for f in H}
for k in range(12):
    A=body((k,0,0))
    for a,b in {sub(h,key(f)) for h in keys for f in A}:
        if a%3 or b%3:continue
        g=(k,a//3,b//3)
        if T.isdisjoint(body(g)) and H&body(g):contacts.add(g)
local=read('local');cat=list(map(tuple,local['poses']))
need(len(cat)==len(set(cat))==781 and set(cat)==contacts,'contact catalogue')
# pose tuple list order is certificate-specific, independently compare full sets.
owners={f:tuple(i for i,g in enumerate(cat) if f in body(g)) for f in H}
covers=[];nodes=0
def enumerate_stars(todo,occupied,chosen):
    global nodes
    nodes+=1;need(nodes<=50000,'budget unresolved')
    if not todo:covers.append(tuple(sorted(chosen)));return
    # deterministic choose first uncovered face in fixed sorted order, not min menu
    f=min(todo)
    for i in owners[f]:
        B=body(cat[i])
        if occupied.isdisjoint(B):enumerate_stars(todo-B,occupied|B,chosen+[i])
enumerate_stars(H,frozenset(T),[])
need(len(covers)==len(set(covers))==58,'star count/duplicates')
indices=list(map(tuple,local['stars']))
need(set(covers)==set(indices),'full exact star set mismatch')
stars=[tuple(cat[i] for i in row) for row in indices]
live=set().union(*map(set,stars))
need(len(live)==42 and all(v%2==0 and (u-v)%6==0 for k,u,v in live),'coarse')
print('halo-face alignment',len(contacts),'contacts; independent first-face enumeration',nodes,'nodes',len(covers),'exact stars; 42 participants all coarse')
# Independent relaxed endpoint incidences. Collapse identical rows, disregard all body
# interference except actual slot disjointness, retaining all 3-sector fractional rows.
slotid={x:i for i,x in enumerate(slots)}
def mask(z):return sum(1<<i for i in z)
rows={(mask(i for i,(v,j) in enumerate(slots) if wedge(v,j) in body(g)),False) for g in contacts}
triples={(mask(slotid[(v,(j+l)%6)] for l in range(3)),True) for v,j in slots if all((v,(j+l)%6) in slotid for l in range(3))}
A=rows|triples;Rs={i:[(a,t) for a,t in A if a>>i&1] for i in range(len(slots))}
@lru_cache(None)
def relaxed(U):
    if not U:return (1,0)
    need(relaxed.cache_info().misses<50000,'relaxed budget unresolved')
    # choose least indexed uncovered slot, never use registered-body collisions
    i=(U&-U).bit_length()-1
    counts=[0,0]
    for a,t in Rs[i]:
        if a&U!=a:continue
        x,y=relaxed(U^a)
        if t:counts[1]+=x+y
        else:counts[0]+=x;counts[1]+=y
    return tuple(counts)
R=relaxed((1<<len(slots))-1)
need(len(rows)==345 and len(triples)==50 and R==(1364,0),'relaxed counts')
print('relaxed registration',len(rows),len(triples),R,'states',relaxed.cache_info().misses)
# Independent support recurrence and exact trace verification with no producer masks.
@lru_cache(None)
def relative_star(g,i):return tuple(prod(g,h) for h in stars[i])
def fits(placed,occupied,Q):return all(p in placed or occupied.isdisjoint(body(p)) for p in Q)
support=[set(),set(range(58))]
for depth in range(2,7):
    S=set()
    for i,st in enumerate(stars):
        P=set(st)|{I};occ=frozenset().union(*(body(g) for g in P))
        if all(any(fits(P,occ,relative_star(g,j)) for j in support[-1]) for g in st):S.add(i)
    support.append(S)
need(list(map(len,support[1:]))==[58,20,14,13,12,11],'support')
print('direct support recurrence',list(map(len,support[1:])))
def distances(P):
    seen={I:0};front={I};pending=set(P)-front;d=0
    while pending:
        hit=set().union(*(verts(g) for g in front))
        front={g for g in pending if not hit.isdisjoint(verts(g))}
        need(front,'disconnected')
        d+=1
        for g in front:seen[g]=d
        pending-=front
    return seen
trace=read('trace6')
def replay(tree):
    need(type(tree['K']) is int and tree['K']==6 and tree['status']=='closed','wrong target')
    need(tree['stars']==[list(i) for i in indices],'star listing')
    need(tree['support']==[mask(s) for s in support],'support listing')
    steps=tree['steps'];pos=0;dead=0;tests=0;peak=0;roots={}
    def traverse(P,done):
        nonlocal pos,dead,tests,peak
        need(pos<len(steps) and pos<30000,'truncated/budget');rec=steps[pos];pos+=1
        need(type(rec) is list and len(rec)==2 and all(type(x) is int for x in rec),'malformed record')
        i,b=rec;need(0<=i<len(P) and b>=0,'bad record')
        placed=set(P);occ=frozenset().union(*(body(g) for g in P))
        need(len(P)==len(placed) and len(occ)==69*len(P),'overlap/repetition')
        d=distances(P);g=P[i];need(d[g]<6 and g not in done,'invalid inner obligation')
        menu=[]
        for j in sorted(support[6-d[g]]):
            tests+=1
            Q=relative_star(g,j)
            if fits(placed,occ,Q):menu.append((j,[p for p in Q if p not in placed]))
        need(b==mask(j for j,_ in menu),'exact menu inequality')
        if not menu:dead+=1
        peak=max(peak,len(P))
        for j,extra in menu:
            a,z=pos,dead
            traverse(P+extra,done|{g})
            if len(P)==1:roots[j]=(pos-a,dead-z)
    traverse([I],set());need(pos==len(steps),'unused records')
    return pos,dead,tests,peak,roots
stats=replay(trace);need(stats[:2]==(710,103),'trace counts')
print('trace replay nodes/dead/option tests/peak/root subtrees',stats)
from copy import deepcopy
def reject(label,edit):
    t=deepcopy(trace);edit(t)
    try:replay(t)
    except ValueError as e:print('mutation rejected:',label,str(e));return
    raise ValueError('accepted mutation '+label)
reject('root option missing',lambda t:t['steps'][0].__setitem__(1,t['steps'][0][1]&(t['steps'][0][1]-1)))
reject('last record absent',lambda t:t['steps'].pop())
reject('trailing record',lambda t:t['steps'].append([0,0]))
reject('star absent',lambda t:t['stars'].pop())
reject('unsupported bit',lambda t:t['support'].__setitem__(6,t['support'][6]^1))
reject('boolean obligation',lambda t:t['steps'][0].__setitem__(0,False))
reject('negative obligation',lambda t:t['steps'][0].__setitem__(0,-1))
reject('premature empty',lambda t:t['steps'][1].__setitem__(1,0))
# First reconstructed inner rooted layers require all preceding vertex fans, regardless of topology.
def strict_check(name,strict):
    J=read(name);P=list(map(tuple,J['poses']))
    need(all(len(p)==3 and all(type(x) is int for x in p) and 0<=p[0]<12 for p in P),'bad pose')
    d=distances(P);need([d[g] for g in P]==J['levels'],'wrong labels')
    faces=set();last=set();rims=[]
    for i in range(max(d.values())+1):
        for g in P:
            if d[g]==i:
                B=body(g);need(faces.isdisjoint(B),'witness overlap');faces|=B
        inc=Counter(v for f in faces for v in f)
        need(all(inc[v]==6 for v in last),'not fully enclosed')
        last=set(inc)
        E=Counter(e for f in faces for e in combinations(f,2))
        b={e for e,c in E.items() if c==1};degrees=Counter(p for e in b for p in e)
        chi=len(inc)-len(E)+len(faces)
        if strict:
            need(chi==1 and all(x==2 for x in degrees.values()),'not disk')
            adj=defaultdict(set)
            for a,c in b:adj[a].add(c);adj[c].add(a)
            seen=set();queue=[next(iter(adj))]
            while queue:
                a=queue.pop()
                if a not in seen:seen.add(a);queue.extend(adj[a]-seen)
            need(len(seen)==len(adj),'multiple boundaries')
        rims.append((chi,sum(x!=2 for x in degrees.values())))
    print(name,'copies',len(P),'layers',sorted(Counter(d.values()).items()),'prefix topology',rims)
    return d,P
def graph(P,edges_only=False):
    vv={g:verts(g) for g in P}
    ee={g:{e for f in body(g) for e in combinations(f,2)} for g in P} if edges_only else vv
    adj={g:set() for g in P}
    for g,h in combinations(P,2):
        if not ee[g].isdisjoint(ee[h]):adj[g].add(h);adj[h].add(g)
    dq=deque([I]);dist={I:0}
    while dq:
        g=dq.popleft()
        for h in adj[g]:
            if h not in dist:dist[h]=dist[g]+1;dq.append(h)
    return adj,dist
for name in ['observed5','strict-92','strict-98']:
    d,P=strict_check(name,True)
    J=read(name)
    A,B=graph(P);E,C=graph(P,True)
    points=sum(len(A[g]-E[g]) for g in P)//2
    changed=sum(B[g]!=C.get(g) for g in P)
    need(B==d,'graph discrepancy')
    need(points=={'observed5':13,'strict-92':11,'strict-98':10}[name],'point count')
    need(sum(g[0]>=6 for g in P)=={'observed5':45,'strict-92':46,'strict-98':51}[name],'reflection count')
    for g in P:
        if d[g]<5:
            need(any(set(relative_star(g,j))==A[g] for j in support[5-d[g]]),'positive pruned')
    print(name,'point-only contacts',points,'distance changes edge-only',changed,'every inner neighborhood survives')
# Actual outer mate collision in 98-rod witness, from atlas pose matrices not row identity.
a=(M[((0,1),(1,0))],24,-42); b=(M[((0,1),(1,0))],8,-34)
mate=(6,10,-20)
W=list(map(tuple,read('strict-98')['poses']));d=distances(W)
need(d[a]==d[b]==5 and prod(a,mate) not in W,'outer condition')
need(len(body(prod(a,mate))&body(b))==42,'outer mate collision')
print('outer level 5 mate incompatible: 42 shared exact triangles')
strict_check('weak-control',False)
try:strict_check('weak-control',True)
except ValueError as e:print('strict weak-control rejected:',e)
else:raise ValueError('weak control accepted as strict')
print('PASS independent geometry, primitive refutation, local relaxed bridge and strict lower checks')
