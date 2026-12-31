"""Independent controls in the fine axial chart. Python 3.9+, no dependencies."""
import hashlib
import json
import sys
from collections import Counter, defaultdict, deque
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    'n4': (4, 5, 99, 'n4.json', '44f65ecb418aae329cb2277b9344379292fc448331e036300e0da2264605def1'),
    'n5': (5, 5, 122, 'n5.json', 'b6236864cff1b8a244124843f74ce4084cb70d771983a046b0069eae9d3b4608'),
    'n6': (6, 6, 171, 'n6.json', '02771288ada906267a8d3e58671061769ad366f30b77b4182194d74570f44c76'),
    'n6changed': (6, 6, 171, 'n6-one-change.json', 'e0c912e9e7b065bc7aa8e1ba8891cc4fc1c5c422baa28ebd4207448f0f387b86')
}

class Reject(ValueError):
    pass

def require(cond, message):
    if not cond:
        raise Reject(message)

D = ((1,0), (0,1), (-1,1), (-1,0), (0,-1), (1,-1))
ID = (1,0,0,1,0,0)

def add(p,q):
    return p[0]+q[0], p[1]+q[1]

def act(g,p):
    a,b,c,d,u,v = g
    x,y = p
    return a*x+b*y+u, c*x+d*y+v

def motion(fn):
    u,v = fn((0,0))
    x,y = fn((1,0))
    z,w = fn((0,1))
    return x-u,z-u,y-v,w-v,u,v

def word(p):
    x,y = p
    return x+y-2,4-y

def definition(n):
    faces = set()
    for i in range(n):
        q = (2*i,-4*i)
        tooth = add(q,(2,0))
        between = add(q,(2,-2))
        for ray,ray2 in zip(D,D[1:]+D[:1]):
            faces.add(tuple(sorted((add(q,ray),add(q,ray2),add(q,add(ray,ray2))))))
            for p in q,tooth,between:
                t = (p, add(p,ray), add(p,ray2))
                if p == between and i == n-1 and sum(y for x,y in t) < 3*p[1]:
                    continue
                faces.add(tuple(sorted(t)))
    require(len(faces)==24*n-3, 'Definition 3 area')
    return faces

def compare_boundary(n, rod, start, digits):
    # Reconstruct the whole rim in word coordinates. Only n4 supplies its own word.
    edges = Counter(e for t in rod for e in combinations(sorted(map(word,t)),2))
    rim = {e for e,count in edges.items() if count==1}
    p = start
    seen = set()
    for s in digits:
        require(p not in seen, 'revisited boundary vertex')
        seen.add(p)
        q = add(p,D[int(s)])
        e = tuple(sorted((p,q)))
        require(e in rim, 'boundary word edge')
        rim.remove(e)
        p = q
    require(p==start and not rim, 'word incompleteness')

def inputs():
    out = {}
    originals = {}
    for key,(n,K,count,name,digest) in SOURCES.items():
        data = (HERE/'inputs'/name).read_bytes()
        require(hashlib.sha256(data).hexdigest()==digest, 'changed input '+name)
        rows = json.loads(data)
        start = (-2*n-2,4*n+1)
        digits = '540543'*(n-1)+'540510'+'012312'*(n-1)+'012313343'
        if key=='n4':
            require((tuple(rows['start']),rows['word'],rows['depth'])==(start,digits,K), 'n4 metadata')
            rows = rows['poses']
        compare_boundary(n,definition(n),start,digits)
        require(len(rows)==count, 'input length')
        require(all(len(r)==7 and all(type(x) is int for x in r) for r in rows),'raw row')
        originals[key] = rows
        poses = [motion(lambda p: word(act(r[1:],word(p)))) for r in rows]
        out[key] = dict(n=n, K=K, poses=poses, distances=[r[0] for r in rows])
    require([i for i,(a,b) in enumerate(zip(originals['n6'],originals['n6changed'])) if a!=b]==[120],
            'replacement index')
    require(originals['n6changed'][120]==[6,0,1,1,0,-34,-10], 'replacement value')
    return out

def validate_pose(g):
    require(len(g)==6 and all(type(v) is int for v in g), 'integer pose')
    a,b,c,d,u,v = g
    # Gram test in the fine basis. L = <(2,-4),(2,2)>.
    norm = lambda x,y: x*x+x*y+y*y
    require(norm(a,c)==norm(b,d)==norm(a-b,c-d)==1, 'isometry')
    require((u-v)%6==0 and (2*u+v)%6==0, 'star lattice')

def body(rod,g):
    return [tuple(sorted(act(g,p) for p in t)) for t in rod]

def contacts(indices,incidence):
    graph = [set() for i in indices]
    for ids in incidence.values():
        for i,j in combinations(ids,2):
            graph[i].add(j)
            graph[j].add(i)
    return graph

def levels(graph):
    q = deque([0])
    d = [None for row in graph]
    d[0] = 0
    while q:
        i = q.popleft()
        for j in graph[i]:
            if d[j] is None:
                d[j] = 1+d[i]
                q.append(j)
    return d

def mate(n,g):
    b = 2-4*n
    return motion(lambda p: act(g,(p[0]+p[1]-b,2*b-p[1])))

def rows(n,g):
    for shift in ((-2,-2),(-4,2)):
        h = motion(lambda p: act(g,add(p,shift)))
        yield h,mate(n,h)

def topology(K,d,owner):
    result = []
    for k in range(K+1):
        # Closed contact prefixes are connected, so Euler gives bounded components.
        fs = [t for t,i in owner.items() if d[i]<=k]
        es = Counter(e for t in fs for e in combinations(t,2))
        vs = {p for e in es for p in e}
        degree = Counter(p for e,c in es.items() if c==1 for p in e)
        result.append(dict(holes=1-len(vs)+len(es)-len(fs),
                           pinches=sorted(p for p in degree if degree[p]!=2)))
    return result

def inspect(n,K,poses,distances):
    require(len(poses)==len(distances) and poses and poses[0]==ID, 'centre or row count')
    require(all(type(d) is int and 0<=d<=K for d in distances),'level syntax')
    for g in poses:
        validate_pose(g)
    index = {g:i for i,g in enumerate(poses)}
    require(len(index)==len(poses), 'duplicate pose')
    rod = definition(n)
    ids = range(len(poses))
    owner = {}
    at = defaultdict(set)
    edge = defaultdict(set)
    vertices = [set() for i in ids]
    for i,g in enumerate(poses):
        for t in body(rod,g):
            require(t not in owner, 'interior overlap')
            owner[t] = i
            for p in t:
                vertices[i].add(p)
                at[p].add(i)
            for e in combinations(t,2):
                edge[e].add(i)
    graph = contacts(ids,at)
    d = levels(graph)
    require(None not in d, 'disconnected')
    require(d==distances,'level mismatch')
    egraph = contacts(ids,edge)
    edge_levels = levels(egraph)
    # Check every individual old vertex with its six actual triangles. A face with
    # owner later than d[i]+1 would also fail the required next-prefix enclosure.
    seen = Counter()
    exposed = set()
    for i in ids:
        for p in vertices[i]:
            for v,w in zip(D,D[1:]+D[:1]):
                t = tuple(sorted((p,add(p,v),add(p,w))))
                j = owner.get(t)
                if j is None:
                    require(d[i]==K,'open inner sector')
                    exposed.add(i)
                elif i!=j and d[i]<K:
                    require(d[j]<=d[i]+1, 'late owner')
                    seen[(i,j)] += 1
    require(set(seen)=={(i,j) for i in ids if d[i]<K for j in graph[i]},'contact accounting')

    # First test unconditional implications on actual occupied poses.
    partner = [index.get(mate(n,g)) for g in poses]
    pairs = set()
    row_pairs = set()
    for i,g in enumerate(poses):
        j = partner[i]
        if d[i]<K:
            require(j is not None, 'required mate absent')
        if j is None:
            continue
        require(i==partner[j] and j in graph[i], 'mate contact')
        pairs.add(tuple(sorted((i,j))))
        if d[i]<K and d[j]<K:
            choices = [(index[u],index[v]) for u,v in rows(n,g) if u in index and v in index]
            require(choices, 'required row absent')
            row_pairs.add(tuple(sorted((i,j))))
    # Then test every realised contact-owner implication, indexed by requester.
    menus = Counter()
    for i,j in seen:
        width = 1
        if d[i]<=K-2:
            require(partner[j] is not None, 'owner mate')
            width = 2
            if d[i]<=K-3:
                require(tuple(sorted((j,partner[j]))) in row_pairs,'owner adjacent row')
                width = 4
        menus[width] += 1

    blocked = {}
    for i in ids:
        if partner[i] is None:
            hits = Counter(owner[t] for t in body(rod,mate(n,poses[i])) if t in owner)
            if hits:
                blocked[i] = dict(sorted(hits.items()))
    out = dict(shells=[d.count(k) for k in range(K+1)], faces=len(owner),
               contacts=sum(map(len,graph))//2,
               only_points=sum(len(graph[i]-egraph[i]) for i in ids)//2,
               changed_if_edge_only=[i for i in ids if edge_levels[i]!=d[i]],
               exposed_outer=len(exposed), mates_required=sum(x<K for x in d),
               paired=len(pairs), unpaired=partner.count(None),
               pairs_requiring_row=len(row_pairs), owner_contacts_by_width=dict(sorted(menus.items())),
               outer_mate_collisions=blocked, prefix_topology=topology(K,d,owner))
    return out,edge_levels

def mutations(w,edge_d):
    # Bypass file hash guard and exercise semantic checks.
    def trial(name,key,why,**changes):
        try:
            inspect(**dict(w[key],**changes))
        except Reject as ex:
            require(str(ex)==why, 'wrong rejection for '+name+': '+str(ex))
            print('rejected',name,'/',why)
            return
        raise Reject('accepted '+name)

    p = w['n4']['poses']
    d = w['n4']['distances']
    trial('duplicate','n4','duplicate pose',poses=p[:-1]+[p[0]])
    trial('bool coefficient','n4','integer pose',poses=p[:-1]+[(True,)+p[-1][1:]])
    trial('singular map','n4','isometry',poses=p[:-1]+[(1,1,0,0,0,0)])
    trial('unregistered shift','n4','star lattice',poses=p[:-1]+[(1,0,0,1,1,0)])
    trial('unreachable','n4','disconnected',poses=p[:-1]+[(1,0,0,1,6000,0)])
    trial('omit outer 97','n4','open inner sector',poses=p[:97]+p[98:],distances=d[:97]+d[98:])
    trial('wrong layer','n4','level mismatch',distances=d[:-1]+[4])
    d6 = w['n6']['distances']
    require((d6[92],edge_d[92])==(5,6),'point-contact sensitivity')
    trial('edge distance 92','n6','level mismatch',distances=d6[:92]+[edge_d[92]]+d6[93:])
    trial('stretch five to six','n5','open inner sector',K=6)
    vals = w['n6changed']
    trial('extra mate 120','n6changed','interior overlap',
          poses=vals['poses']+[mate(6,vals['poses'][120])],distances=vals['distances']+[6])

def main():
    require(sys.argv[1:] in ([],['--write']), 'usage: verify.py [--write]')
    w = inputs()
    reports = {}
    edge = {}
    for label,values in w.items():
        reports[label],edge[label] = inspect(**values)
        print(label,json.dumps(reports[label],separators=(',',':')))
    require(reports['n4']['outer_mate_collisions'][98].get(88)==90, 'n4 sensitivity')
    require(reports['n6changed']['outer_mate_collisions'][120]=={118:90},'replacement sensitivity')
    require(w['n6changed']['distances']==w['n6']['distances'],'changed levels')
    mutations(w,edge['n6'])
    for name,obj,indent in [('witnesses.json',w,None),('results.json',reports,2)]:
        content = json.dumps(obj,indent=indent,separators=(',',':'))+'\n'
        path = HERE/name
        if sys.argv[1:]:
            path.write_text(content,encoding='utf-8')
        require(path.read_bytes()==content.encode(), 'record mismatch '+name)
    print('verified four controls and ten corruptions')

if __name__=='__main__':
    main()
