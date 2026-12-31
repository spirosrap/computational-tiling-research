"""Standalone verifier of finite local implications; see README.md for Euclidean premises.

All geometry is rebuilt from triangles. Only the proposed deletions and their
reason indices are input. No search or original package module is imported.
"""
import hashlib
from itertools import product
import json
from pathlib import Path

I = (1,0,0,1,0,0)
# Unit rays in the axial basis, in positive order.
RAYS = ((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def norm(x,y):
    return x*x+x*y+y*y


# The basis and its difference must all have unit length. Every lattice
# unit vector has both coordinates in {-1,0,1} by completing the square.
ORTHO = sorted((a,b,c,d) for a,b,c,d in product((-1,0,1), repeat=4)
               if norm(a,c)==norm(b,d)==norm(a-b,c-d)==1 and abs(a*d-b*c)==1)


def point(g,p):
    a,b,c,d,x,y = g
    i,j = p
    return (a*i+b*j+x,c*i+d*j+y)


def compose(g,h):
    a,b,c,d,x,y = g
    A,B,C,D,u,v = h
    return (a*A+b*C, a*B+b*D, c*A+d*C,c*B+d*D) + point(g,(u,v))


def shift(v):
    return I[:4]+v


def add(p,v):
    return (p[0]+v[0],p[1]+v[1])


def fan(p):
    return [(p,add(p,d),add(p,RAYS[(k+1)%6])) for k,d in enumerate(RAYS)]


def shape(n):
    # Definition 3, complete vertex triples, last between cut at height y.
    triangles = []
    for i in range(n):
        p = (2*i,-4*i)
        for _,u,v in fan(p):
            opposite = (u[0]+v[0]-p[0],u[1]+v[1]-p[1])
            triangles.extend(((p,u,v),(u,v,opposite)))
        triangles.extend(fan(add(p,(2,0))))
        q = add(p,(2,-2))
        triangles.extend(t for t in fan(q) if i+1<n or min(y for x,y in t)>=q[1])
    require(len({frozenset(t) for t in triangles})==len(triangles)==24*n-3,
            'Definition 3 count or duplicate')
    return triangles


def key(t):
    # Each axial unit square has two unit faces, distinguished by
    # presence of its south-west vertex.
    x = min(i for i,j in t)
    y = min(j for i,j in t)
    up = int((x,y) not in t)
    require(set(t)=={(x+1,y),(x,y+1),(x+up,y+up)},'non-unit face')
    return (x,y,up)


def sumkey(k):
    x,y,b = k
    return 3*x+b+1,3*y+b+1


def image(tris,g):
    return [tuple(point(g,v) for v in t) for t in tris]


def boundary_box(tris):
    P = {v for t in tris for v in t}
    return [(min(a),max(a)) for a in zip(*((x,y,x+y) for x,y in P))]


def candidates(tris,seed,halo):
    """Bounding box scan of ALL primitive disjoint touching copies.

    Closed meeting forces the projections to meet, even at an endpoint.
    A meeting of disjoint aligned bodies includes a common vertex, so the
    guest then takes some complete face in the seed's vertex halo.
    """
    B = boundary_box(seed)
    occupied = {key(t) for t in seed}
    require(len(occupied)==len(seed),'seed overlap')
    guests = {}
    signatures = set()
    for M in ORTHO:
        oriented = image(tris,M+(0,0))
        shape_keys = [key(t) for t in oriented]
        limits = [(a-d,b-c) for (a,b),(c,d) in zip(B,boundary_box(oriented))]
        (l,r),(s,t),(lo,hi) = limits
        u,v = min(x for x,y,j in shape_keys),min(y for x,y,j in shape_keys)
        signatures.add(frozenset((x-u,y-v,j) for x,y,j in shape_keys))
        for dx in range(l,r+1):
            for dy in range(max(s,lo-dx),min(t,hi-dx)+1):
                G = frozenset((x+dx,y+dy,o) for x,y,o in shape_keys)
                if G.isdisjoint(occupied) and not G.isdisjoint(halo):
                    guests[M+(dx,dy)] = G
    require(len(signatures)==12,'non-unique oriented images')
    return guests


class Instance:
    """An alternative is one entire guest or one formal half-plane."""

    def __init__(self,tris,seed,angular):
        vertices = {v for f in seed for v in f}
        occupied = {key(t) for t in seed}
        slots = {p+(i,):key(t) for p in vertices for i,t in enumerate(fan(p))}
        outside = {s:f for s,f in slots.items() if f not in occupied}
        H = set(outside.values())
        self.halo_count = len(H)
        guests = candidates(tris,seed,H)
        self.real = len(guests)
        # For a single rod keep different occurrences of a face at different
        # vertices separate. For row tests use one requirement per whole face.
        self.demands = sorted(outside) if angular else sorted(map(sumkey,H))
        inverse = {f:set() for f in H}
        indices = {q:i for i,q in enumerate(self.demands)}
        if angular:
            for q,f in outside.items():
                inverse[f].add(indices[q])
        else:
            for f in H:
                inverse[f].add(indices[sumkey(f)])
        self.names = sorted(guests)
        self.body = [guests[g] for g in self.names]
        self.takes = [{j for f in G & H for j in inverse[f]} for G in self.body]
        if angular:
            for x,y,k in self.demands:
                triple = {(x,y,(k+i)%6) for i in range(3)}
                if triple.issubset(outside):
                    self.names.append((x,y,k))
                    self.body.append(frozenset())
                    self.takes.append({indices[q] for q in triple})
        self.owners = [set() for q in self.demands]
        for i,rights in enumerate(self.takes):
            require(bool(rights),'candidate without a demand')
            for j in rights:
                self.owners[j].add(i)
        record = [self.names,self.demands,[sorted(h) for h in self.owners]]
        self.index = hashlib.sha256(json.dumps(record,separators=(',',':')).encode()).hexdigest()

    def compatible(self,i,j):
        # A guest may support its own uses. Distinct objects must be
        # compatible simultaneously in all slots and throughout their bodies.
        return i==j or (self.takes[i].isdisjoint(self.takes[j])
                        and self.body[i].isdisjoint(self.body[j]))

    def replay(self,proof,absent):
        fields(proof,('erase','empty'))
        require(type(proof['erase']) is list,'bad trace')
        live = set(range(len(self.names)))
        for g in absent:
            require(g in self.names[:self.real],'omission not a real contact')
            live.remove(self.names.index(g))
        clauses = [s & live for s in self.owners]
        for step in proof['erase']:
            require(type(step) is list and len(step)==2,'malformed deletion')
            i,h = step
            require(type(i) is int and i in live,'missing or repeated alternative')
            require(type(h) is int and 0<=h<len(clauses),'bad support index')
            require(clauses[h] and all(not self.compatible(i,j) for j in clauses[h]),
                    'false or vacuous support deletion')
            live.remove(i)
            for slot in self.takes[i]:
                clauses[slot].remove(i)
        last = proof['empty']
        if absent:
            require(type(last) is int and 0<=last<len(clauses) and not clauses[last],
                    'omission needs a genuinely empty clause')
            return None
        require(last is None and all(clauses),'unrestricted control must stay open')
        # Also require a complete fixed point, so truncation cannot silently
        # change the reported live set even where a superset would be safe.
        for i in live:
            for available in clauses:
                require(any(self.compatible(i,j) for j in available),'unfinished deletion trace')
        return [self.names[i] for i in sorted(live)]


def fields(x,keys):
    require(type(x) is dict and set(x)==set(keys),'object fields or case set')


def lattice(p):
    # Inverse of [(2,-4),(2,2)] applied to p.
    u,v = p
    return (u-v)%6==0 and (2*u+v)%6==0


def verify_one(n,proof):
    fields(proof,('single','pair'))
    a,b = proof['single'],proof['pair']
    fields(a,('full','withoutMate','index'))
    fields(b,('full','00','01','10','11','index'))
    T = shape(n)
    y = 2-4*n
    J = (1,1,0,-1,-y,2*y)
    require(len(ORTHO)==12 and J[:4] in ORTHO and compose(J,J)==I,'bad reflection')
    R,L = shift((-2,-2)),shift((-4,2))
    require(compose(compose(J,R),J)==L,'wrong row symmetry')
    for M in ORTHO:
        for v in ((2,-4),(2,2)):
            require(lattice(point(M+(0,0),v)),'lattice must be invariant')
    require(all(lattice(g[4:]) for g in (J,R,L)),'seed off lattice')
    S = T+image(T,J)
    for row in (R,L):
        placed = S+image(S,row)
        require(len({key(t) for t in placed})==len(placed),'pair or row overlaps')
    single = Instance(T,T,True)
    require(single.index==a['index'],'angular index mismatch')
    survivors = single.replay(a['full'],[])
    require(all(len(g)==6 and lattice(g[4:]) for g in survivors),'formal or off-lattice survived')
    require(J in survivors,'mate not live in control')
    single.replay(a['withoutMate'],[J])
    pair = Instance(T,S,False)
    require(pair.index==b['index'],'pair index mismatch')
    base = pair.replay(b['full'],[])
    for i,U in enumerate((I,J)):
        for j,V in enumerate((I,J)):
            omit = [compose(R,U),compose(L,V)]
            require(all(o in base for o in omit),'missing row guest in control')
            pair.replay(b[str(i)+str(j)],omit)
    return {'faces':len(T),'halo':single.halo_count,'slots':len(single.demands),
            'primitive_contacts':single.real,'formal':len(single.names)-single.real,
            'survivors':[list(g) for g in survivors],
            'pair_halo':pair.halo_count,'pair_contacts':pair.real,'pair_live':len(base),
            'deletions':{k:{m:len(t['erase']) for m,t in p.items() if m!='index'}
                         for k,p in proof.items()}}


def unique(pairs):
    require(len(dict(pairs))==len(pairs),'duplicate JSON key')
    return dict(pairs)


def verify_all():
    proof = json.loads(Path(__file__).with_name('deletions.json').read_text(),object_pairs_hook=unique)
    fields(proof,('4','5','6'))
    return {str(n):verify_one(n,proof[str(n)]) for n in (4,5,6)}


if __name__=='__main__':
    print(json.dumps(verify_all(),separators=(',',':'),sort_keys=True))
