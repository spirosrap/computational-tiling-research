"""Private offline verifier. Default mode checks BOTH exclusions, with target depth hardwired.
The --paths command only verifies controls. See FORMAT.md for trace syntax.
"""
from collections import Counter,defaultdict
import gc,gzip,json,sys,hashlib
from pathlib import Path
from itertools import combinations

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from mesh import Mesh,I,Invalid,coarse,need,read_face,encoded,decode
from local.fan import verify_all

def read(name):
    with gzip.open(ROOT/'traces'/(name+'.json.gz'),'rt',encoding='ascii') as f:
        return json.load(f)

def index(i,xs):
    need(type(i) is int and 0<=i<len(xs),'invalid reference')
    return xs[i]

def unique(xs,reason):
    ys=frozenset(xs)
    need(len(ys)==len(xs),reason)
    return ys

def require_arrays(x):
    # In particular, True, False and floats cannot alias integer references.
    if type(x) is list:
        for y in x: require_arrays(y)
    else: need(type(x) in (int,str),'illegal scalar type')

class Evidence:
    def __init__(self,data,m,K,path):
        require_arrays(data)
        kind='path' if path else 'close'
        need(type(data) is list and len(data)==8 and data[:4]==['paired/1',m.n,K,kind],
             'wrong header or requested problem')
        need(path or (K==6 and m.n in (4,5)),'unsupported negative target')
        _,_,_,_,positions,options,self.menus,self.cases=data
        self.poses=[]
        for p in positions:
            need(type(p) is list and all(type(x) is int for x in p),'invalid pose')
            g=decode(p)
            need(coarse(*g[4:]),'off-lattice pose')
            self.poses.append(g)
        unique(self.poses,'duplicate pose ID')
        self.options=[]
        for a in options:
            need(type(a) is list and len(a) in (1,2,4),'invalid option size')
            rods=self.group(a)
            need(m.disjoint(rods),'internal overlap in option')
            self.options.append(rods)
        unique(self.options,'duplicate option ID')
        self.families=[]
        for c in self.menus:
            need(type(c) is list,'malformed menu')
            self.families.append(unique([index(i,self.options) for i in c],'duplicate alternative'))
        unique(self.families,'duplicate menu ID')
        self.used=set()
        self.usedposes=set()

    def group(self,ids):
        need(type(ids) is list,'expected pose list')
        return unique([index(i,self.poses) for i in ids],'repeated pose in bundle')

    def finished(self):
        need(self.used==set(range(len(self.menus))),'unreferenced menu')
        usedopts={a for c in self.menus for a in c}
        need(usedopts==set(range(len(self.options))),'unreferenced option')
        for a in self.options: self.usedposes.update(a)
        need(self.usedposes==set(self.poses),'unreferenced pose')

def fixed_point(m,C,choices):
    # Supplemental maximality check, independent of the supplied reasons. For
    # each physical pose gather the option IDs with a distinct colliding rod.
    uses=defaultdict(set)
    for i in set.union(*C):
        for p in choices[i]: uses[p].add(i)
    by_face=defaultdict(set)
    for p in uses:
        for f in m.body(p): by_face[f].add(p)
    bad={i:set() for ids in uses.values() for i in ids}
    for p,ids in uses.items():
        others=set().union(*(by_face[f] for f in m.body(p)))
        others.remove(p)
        clash=set().union(*(uses[q] for q in others))
        for i in ids: bad[i].update(clash)
    for c in C:
        need(not set.intersection(*(bad[i] for i in c)),'support not at fixed point')

class Replay:
    def __init__(self,data,m,K=6,witness=None):
        self.m=m
        self.K=K
        self.witness=witness
        self.e=Evidence(data,m,K,witness is not None)
        self.stats=Counter()
        self.summary=[]
        self.transcript=[]

    def demands(self,W,d,B):
        """No representative-face or omitted-mate shortcut. Generate each actual
        vacant face separately, including later ones with the same family."""
        m,K=self.m,self.K
        can={}
        def okay(p):
            if p not in can: can[p]=p in W or B.isdisjoint(m.body(p))
            return can[p]
        row_seen=set()
        expected={}
        bundles={}
        for g,r in d.items():
            if r>=K: continue
            h=m.mate(g)
            need(h in W,'premature demand without mate')
            if d[h]<K and h not in row_seen:
                row_seen.add(g)
                self.stats['pair_checks']+=1
                rows=m.rows(g)
                if not any(row<=W for row in rows):
                    fam=frozenset(row for row in rows if all(map(okay,row)))
                    expected[g,None]=expected[h,None]=fam
                    self.stats['unsatisfied_rows']+=1
            width=1 if r==K-1 else 2 if r==K-2 else 4
            for f,guests in m.halo_owners(g):
                if f in B: continue
                self.stats['faces_'+str(width)]+=1
                menu=set()
                for p in guests:
                    key=p,width
                    if key not in bundles:
                        good=[]
                        if okay(p):
                            if width==1: good=[frozenset([p])]
                            elif okay(m.mate(p)):
                                pair=m.pair(p)
                                if width==2: good=[pair]
                                else:
                                    good=[pair|row for row in m.rows(p) if all(map(okay,row))]
                        bundles[key]=good
                    menu.update(bundles[key])
                expected[g,f]=frozenset(menu)
        return expected

    def compare(self,refs,expected,d):
        ev=self.e
        ids=[]
        for ref in refs:
            need(type(ref) is list and len(ref) in (3,5),'malformed demand')
            mid,r,gid,*xy=ref
            g=index(gid,ev.poses)
            need(g in d and d[g]<self.K,'invalid requester')
            if xy:
                f=read_face(*xy)
                need(r==d[g],'face at incorrect distance')
            else:
                h=self.m.mate(g)
                need(h in d and d[h]<self.K and r==max(d[g],d[h]),'row at incorrect distance')
                f=None
            fam=index(mid,ev.families)
            need((g,f) in expected,'inactive demand')
            need(fam==expected[g,f],'incomplete or spurious menu')
            ids.append(mid)
            ev.used.add(mid)
        unique(ids,'duplicate residual demand')
        supplied={ev.families[i] for i in ids}
        actual=set(expected.values())
        need(supplied==actual,'missing residual menu (%d of %d)'%(len(supplied),len(actual)))
        self.stats['distinct_menus']+=len(ids)
        return [set(ev.menus[i]) for i in ids]

    def reduce(self,C,batches):
        """Literal support test on whole physical sets. A batch uses the live
        support list *before* that batch, then deletes its IDs globally."""
        choices=self.e.options
        using=defaultdict(list)
        for c in C:
            for i in c: using[i].append(c)
        for ci,ids in batches:
            support=index(ci,C)
            need(support and type(ids) is list and ids,'vacuous support')
            unique(ids,'duplicate deletion')
            for i in ids:
                a=index(i,choices)
                need(i in using,'dead or foreign deletion')
                need(all(self.m.clash(a,choices[j]) for j in support),'compatible support exists')
                if self.witness is not None:
                    need(not a<=self.witness,'deletion of witness option')
            for i in ids:
                for c in using.pop(i): c.remove(i)
            self.stats['deletions']+=len(ids)
            self.stats['batches']+=1

    def process(self,W,path,event):
        ev,m,K=self.e,self.m,self.K
        need(type(event) is list and len(event)>=4,'malformed event')
        word,size,ds,op,*tail=event
        need(word==path and size==len(W),'branch path or size mismatch')
        need(type(op) is str and type(ds) is str,'event fields')
        self.stats['passes']+=1
        self.stats['max_depth']=max(self.stats['max_depth'],len(word))
        self.stats['max_size']=max(self.stats['max_size'],len(W))
        self.stats[op]+=1
        ev.usedposes.update(W)
        if self.witness is not None: need(W<=self.witness,'path leaves witness')
        B=set().union(*(m.body(p) for p in W))
        if op=='overlap':
            need(self.witness is None and ds=='' and len(tail)==4,'overlap state')
            i,j,x,y=tail
            p,q=index(i,ev.poses),index(j,ev.poses)
            f=read_face(x,y)
            need(p!=q and p in W and q in W and f in m.body(p) and f in m.body(q),
                 'no distinct installed collision')
            return []
        need(len(B)==len(W)*(24*m.n-3),'unreported overlap')
        d=m.distances(W)
        need(max(d.values())<=K and ds==''.join(str(d[p]) for p in sorted(W,key=encoded)),
             'wrong shortest distances')
        missing={(r,g,m.mate(g)) for g,r in d.items() if r<K and m.mate(g) not in W}
        self.stats['mate_checks']+=sum(r<K for r in d.values())
        if missing or op=='mate':
            need(op=='mate' and missing and len(tail)==1,'missing or unnecessary mate step')
            given=[(r,index(i,ev.poses),index(j,ev.poses)) for r,i,j in tail[0]]
            need(unique(given,'duplicate mate')==missing,'inexact required mates')
            self.stats['added_mates']+=len(missing)
            return [(path,W|{h for r,g,h in missing})]
        need(len(tail)==3 and all(type(x) is list for x in tail[:2]),'demand event schema')
        refs,batches,result=tail
        expected=self.demands(W,d,B)
        C=self.compare(refs,expected,d)
        if not C or op=='target':
            need(self.witness is not None and op=='target' and not C and not batches
                 and result==[] and W==self.witness and max(d.values())==K,'open or target is not a contradiction')
            return []
        if self.witness is not None:
            need(all(any(ev.options[i]<=self.witness for i in c) for c in C),'missing witness choice')
        if any(not c for c in C) or op=='empty':
            need(self.witness is None and op=='empty' and not batches and not index(result,C),
                 'empty leaf requires a real empty menu')
            return []
        units=[next(iter(c)) for c in C if len(c)==1]
        if units or op=='unit':
            need(op=='unit' and units and not batches,'incorrect singleton step')
            force=frozenset().union(*(ev.options[i] for i in units))-W
        else:
            self.reduce(C,batches)
            if any(not c for c in C) or op=='unsupported':
                need(self.witness is None and op=='unsupported' and not index(result,C),
                     'unsupported leaf requires exhausted menu')
                return []
            fixed_point(m,C,ev.options)
            self.stats['fixed_points']+=1
            force=frozenset().union(*(frozenset.intersection(*(ev.options[i] for i in c)) for c in C))-W
            if force: need(op=='common','common placements required')
            else:
                need(op=='split' and type(result) is list and len(result)==3,'stalled or open leaf')
                ci,order,children=result
                c=index(ci,C)
                need(type(order) is list and len(c)>=2 and unique(order,'duplicate branch option')==c,
                     'split alternatives incomplete')
                need(len(c)<=10,'branch code exceeds one decimal digit')
                needed=[i for i,a in enumerate(order) if self.witness is None or ev.options[a]<=self.witness]
                need(needed and children==needed,'missing or extra child')
                need(all(not ev.options[i]<=W for i in order),'non-growing split')
                self.stats['arity_'+str(len(c))]+=1
                return [(path+str(i),W|ev.options[order[i]]) for i in children]
        need(force and ev.group(result)==force,'wrong forced set')
        self.stats['placed_'+op]+=len(force)
        return [(path,W|force)]

    def check(self):
        wanted={k:W for k,W in self.m.starts.items() if self.witness is None or W<=self.witness}
        cases=self.e.cases
        need(type(cases) is list and len(cases)==len(wanted)>0,'missing or extra starting case')
        for side,j,start,steps in cases:
            key=side,j
            need(key in wanted,'duplicate or invalid start')
            seed=wanted.pop(key)
            need(self.e.group(start)==seed,'wrong six starting poses')
            self.stats['cases']+=1
            before=self.stats.copy()
            todo=[('',seed)]
            for e in steps:
                need(todo,'event after closed tree')
                path,W=todo.pop()
                try:
                    todo.extend(reversed(self.process(W,path,e)))
                except Invalid as err:
                    raise Invalid('%s %d %s size %d: %s'%(side,j,path or '-',len(W),err)) from err
                if e[3] in ('split','unsupported','empty','overlap','target'):
                    self.transcript.append((side,j,path,len(W),e[3]))
            need(not todo,'open branch or premature end')
            diff=self.stats-before
            self.summary.append([side,j,diff['passes'],diff['split'],diff['empty'],diff['unsupported'],diff['overlap'],diff['target']])
        need(not wanted,'uncovered starts')
        self.e.finished()
        s=self.stats
        if self.witness is None:
            need(s['target']==0 and s['empty']+s['unsupported']+s['overlap']>=s['cases'],'incomplete closure')
        else: need(s['target']==1,'control needs exactly one target')
        return dict(sorted(s.items()))

def audited_mesh(n,local):
    m=Mesh(n)
    need(m.live==frozenset(map(tuple,local[str(n)]['survivors'])),'different local survivor sets')
    print('geometry',n,'primitive',local[str(n)]['primitive_contacts'],'coarse',len(m.guests),
          'live',len(m.live),'starts',len(m.starts),flush=True)
    return m

def run(paths=False):
    local=verify_all()
    if paths:
        record=(ROOT/'controls'/'witnesses.json').read_bytes()
        need(hashlib.sha256(record).hexdigest()=='3fc1519275e462b10a4b5d155cee60d2c6fc54d17f660bd74a3c3ad3fdbefc31',
             'control identity, see controls/verify.py')
        w=json.loads(record)
        jobs=[('n4',4,5),('n5',5,5),('n6',6,6),('n6changed',6,6)]
    else: jobs=[('n4',4,6),('n5',5,6)]
    for k,n,K in jobs:
        m=audited_mesh(n,local)
        name=('path-' if paths else 'full-')+k
        target=None
        if paths:
            v=w[k]
            require_arrays([v['n'],v['K'],v['poses'],v['distances']])
            target=unique(list(map(tuple,v['poses'])),'duplicate witness rod')
            need(v['n']==n and v['K']==K and list(map(m.distances(target).__getitem__,map(tuple,v['poses'])))==v['distances'],
                 'wrong control depths')
        checker=Replay(read(name),m,K,target)
        stats=checker.check()
        print(name,'PASS',json.dumps(stats,sort_keys=True),flush=True)
        print('cases',json.dumps(checker.summary,separators=(',',':')),flush=True)
        del checker,m
        gc.collect()
    print('Verified four positive paths.' if paths else 'Both finite traces closed at K=6.')
if __name__=='__main__':
    need(sys.argv[1:] in ([],['--paths']),'usage: python3 -I -OB verify.py [--paths]')
    run(bool(sys.argv[1:]))
