"use strict";
// Only integer decisions. A cell is the axial triple [x,y,k]. A placement
// is an integer matrix in D6 followed by a translation. No JS coercions
// from file strings are used for physical poses.
function certify20(E) {
  const key = x => JSON.stringify(x);
  const demand = (p,msg) => { if (!p) throw Error(msg); };
  const equal = (a,b,msg) => demand(key(a)===key(b),msg);
  const cmp = (a,b) => {
    for (let i=0;i<Math.min(a.length,b.length);i++) {
      const c = Array.isArray(a[i])?cmp(a[i],b[i]):a[i]-b[i];
      if (c) return c;
    }
    return a.length-b.length;
  };
  const ints = (a,n) => Array.isArray(a) && a.length===n && a.every(Number.isSafeInteger);
  const D=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]], I=[1,0,0,1,0,0];
  const group = D.flatMap(([x,y],i)=>[1,5].map(j=>[x,D[(i+j)%6][0],y,D[(i+j)%6][1],0,0]));
  const checkPose = g => demand(ints(g,6) && group.some(s=>s.slice(0,4).every((a,i)=>a===g[i])) && Math.abs(g[4])+Math.abs(g[5])<200,'Matrix or translation');
  const lin=([a,b,c,d],[x,y])=>[a*x+b*y,c*x+d*y];
  const apply=(g,p)=>{const [x,y]=lin(g,p);return [x+g[4],y+g[5]]};
  function mul(g,h) {
    const [a,c]=lin(g,[h[0],h[2]]),[b,d]=lin(g,[h[1],h[3]]);
    return [a,b,c,d,...apply(g,h.slice(4))];
  }
  const inv = ([a,b,c,d,x,y]) => {
    const e=a*d-b*c,f=[d*e,-b*e,-c*e,a*e];
    return [...f,...lin(f,[-x,-y])];
  };
  function tri([x,y,k]) {
    const a=[x+k,y+k],b=[x+1,y],c=[x,y+1];
    return k?[a,c,b]:[a,b,c];
  }
  function transform(g,[x,y,s]) {
    const [a,b]=lin(g,[3*x+s+1,3*y+s+1]);
    const u=Math.floor(a/3), v=Math.floor(b/3), f=a-3*u-1;
    demand((f===1||f===0)&&b-3*v===f+1,'Centroid polarity');
    return [u+g[4],v+g[5],f];
  }
  function perimeter(cells) {
    const edges=new Map();
    for (const t of cells) {
      const V=tri(t);
      for (let i=0;i<3;i++) {
        const p=V[i],q=V[(i+1)%3];
        if (!edges.delete(key([q,p]))) edges.set(key([p,q]),[p,q]);
      }
    }
    return Array.from(edges.values());
  }
  function halo(X) {
    const T=new Set(X.map(key)), H=new Map();
    for(const t of X) for(const [a,b] of tri(t)) {
      for(const u of [[a,b,0],[a-1,b-1,1],[a-1,b,0],[a,b-1,0],[a-1,b,1],[a,b-1,1]])
        if (!T.has(key(u))) H.set(key(u),u);
    }
    return H;
  }
  const id=E.identity, C=E.cut;
  const f=id.source_pairs.trim().split(/\s+/).map(Number);
  demand(ints(f,40) && f.every(x=>Math.abs(x)<50),'Source row');
  const P=[];
  for(let i=0;i<f.length;i+=2) {
    const x=Math.floor(f[i]/3),y=Math.floor(f[i+1]/3),k=f[i]-3*x;
    demand((k===0||k===1) && k===f[i+1]-3*y,'Source encoding');
    P.push([x,y,k]);
  }
  P.sort(cmp);
  equal(P,id.source_frame.shape,'Source geometry');
  demand(id.source_frame.id==='20-15'&&id.source_frame.line===15&&id.record_one_based===8,'Index');
  const cache=new Map();
  function body(g) {
    const k=key(g);
    if (!cache.has(k)) cache.set(k,P.map(t=>transform(g,t)).sort(cmp));
    return cache.get(k);
  }
  const forms=group.map(g=>{
    const A=body(g),x=Math.min(...A.map(t=>t[0])),y=Math.min(...A.map(t=>t[1]));
    return A.map(([a,b,k])=>[a-x,b-y,k]);
  });
  demand(new Set(forms.map(key)).size===12,'Trivial stabilizer');
  equal(forms.sort(cmp)[0],id.canonical_triples,'Canonical coordinates');
  checkPose(id.canonical_vertex_map);
  equal(body(id.canonical_vertex_map),id.canonical_triples,'Canonical map');
  const H=halo(P);
  // Pose enumeration by every same-polarity face alignment.
  function candidates(Q) {
    const U=halo(Q),T=new Set(Q.map(key)),poses=new Map(),seen=new Set();
    for (const g of group) {
      const B=Q.map(t=>transform(g,t));
      for (const [x,y,k] of B) for (const [a,b,s] of U.values()) if (k===s) {
        const h=[...g.slice(0,4),a-x,b-y],j=key(h);
        if (seen.has(j)) continue;
        seen.add(j);
        const A=B.map(([u,v,t])=>[u+h[4],v+h[5],t]).sort(cmp);
        if (!A.some(t=>T.has(key(t)))) poses.set(key(A),{g:h,T:A});
      }
    }
    return Array.from(poses.values()).sort((a,b)=>cmp(a.T,b.T));
  }
  // Include a free three-sector wedge in every possible position.
  function angular() {
    const poses=candidates(P),n=poses.length;
    demand(n===332&&n===C.raw,'Raw contacts');
    const hits=[],rows=[],byCell=new Map(),tokens=[];
    const V=Array.from(new Set(P.flatMap(tri).map(key)),s=>JSON.parse(s)).sort(cmp);
    for (const [x,y] of V) {
      const fan=[];
      for (let i=0;i<6;i++) {
        const p=D[i],q=D[(i+1)%6];
        const t=key([x+Math.min(0,p[0],q[0]),y+Math.min(0,p[1],q[1]),i%2]);
        if (!H.has(t)) {fan.push(-1);continue;}
        const index=rows.length;
        rows.push([]);fan.push(index);
        if (!byCell.has(t)) byCell.set(t,[]);
        byCell.get(t).push(index);
      }
      for (let j=0;j<6;j++) {
        const cells=[fan[j],fan[(j+1)%6],fan[(j+2)%6]];
        if (!cells.includes(-1))tokens.push({v:[[x,y],j],cells});
      }
    }
    for (const p of poses) hits.push(p.T.flatMap(t=>byCell.get(key(t))||[]));
    for (const t of tokens) hits.push(t.cells);
    hits.forEach((B,i)=>B.forEach(j=>rows[j].push(i)));
    const occupied=new Map(),clash=hits.map(()=>new Set());
    for (let i=0;i<n;i++) for (const t of poses[i].T) {
      const z=key(t);if (!occupied.has(z))occupied.set(z,[]);
      occupied.get(z).push(i);
    }
    for(const L of [...rows,...occupied.values()])for(const i of L)for(const j of L)clash[i].add(j);
    const used=new Uint8Array(rows.length),blocked=new Uint16Array(hits.length),stack=[],raw=[];
    function visit(rem) {
      if (!rem) {raw.push(stack.slice().sort((a,b)=>a-b));return;}
      let best=Infinity,Y;
      for(let j=0;j<rows.length;j++)if (!used[j]) {
        let size=0;for(const i of rows[j])if (!blocked[i]&&++size>=best) break;
        if (size===0) return;
        if (size<best){best=size;Y=rows[j];}
      }
      for (const i of Y) if(!blocked[i]) {
        stack.push(i);
        for(const j of hits[i])used[j]=1;
        for(const j of clash[i])blocked[j]++;
        visit(rem-hits[i].length);
        for(const j of clash[i])blocked[j]--;
        for(const j of hits[i])used[j]=0;
        stack.pop();
      }
    }
    visit(rows.length);
    raw.sort((a,b)=>(+(a[a.length-1]>=n))-(+(b[b.length-1]>=n))||cmp(a,b));
    const support=Array.from(new Set(raw.flat().filter(x=>x<n))).sort((a,b)=>a-b);
    const F=support.map(i=>poses[i].g),S=raw.map(L=>L.filter(i=>i<n).map(i=>support.indexOf(i)));
    const extra=raw.map(L=>L.filter(i=>i>=n).map(i=>tokens[i-n].v));
    equal(F,C.poses,'Physical pose order');
    demand(F.length===90&&S.length===4000&&extra.findIndex(q=>q.length)===C.first&&C.first===3998,'Stars');
    demand(C.slip.length===2,'Slips');
    C.slip.forEach((q,j)=>{
      equal(q.body,S[3998+j],'Slip bodies');
      equal(q.flat,extra[3998+j],'Slip wedges');
      equal(q.flat,[[[-2,1],1],[[-2,2],1]],'Flat direction');
      demand(q.body.includes(22)&&q.body.includes(36),'Required blockers');
    });
    return {F,S,rows:rows.length};
  }
  const {F,S,rows}=angular();
  function slides() {
    const rings=perimeter(P);
    demand(rings.length===14,'Perimeter');
    equal(E.slides.map(v=>v.vertex),[[-2,1],[-2,2]],'Slip vertices');
    for(const item of E.slides){
      const [x,y]=item.vertex, motions=new Set();
      for (const [a,b]of rings)for (const g of group) {
        let p=lin(g,a),q=lin(g,b);
        if(g[0]*g[3]-g[1]*g[2]<0)[p,q]=[q,p];
        if(q[0]===p[0]&&q[1]===p[1]+1)motions.add(key([...g.slice(0,4),x-p[0],y-p[1]]));
      }
      demand(motions.size===28,'Edge placements');
      for(const [g,k,j,t]of item.trials){
        demand(motions.delete(key(g))&&[0,1].includes(k)&&[22,36].includes(j),'Test coverage');
        const f=g.slice();f[5]-=k;
        for(const m of [f,F[j]])demand(body(m).some(z=>cmp(z,t)===0)&&ints(t,3),'Slide triangle');
      }
      demand(!motions.size,'Missing open interval');
    }
  }
  slides();

  // Rebuild compatibility masks from real footprints alone. A token
  // contributes no body to this necessary relaxation.
  const one=i=>1n<<BigInt(i),all=one(S.length)-1n;
  const by=F.map(()=>0n);
  S.forEach((L,i)=>L.forEach(p=>by[p]|=one(i)));
  const ids=new Map(F.map((g,i)=>[key(g),i])),occ=new Map(),restrict=new Map([[key(I),all]]);
  F.forEach((g,q)=>{
    restrict.set(key(g),by[q]);
    for (const t of body(g))occ.set(key(t),(occ.get(key(t))||0n)|by[q]);
  });
  const middle=new Set(P.map(key));
  function allowed(g) {
    const z=key(g);
    if(restrict.has(z))return restrict.get(z);
    let mask=all;
    for(const t of body(g)) {
      const k=key(t);
      if(H.has(k)||middle.has(k)){mask=0n;break;}
      mask&=~(occ.get(k)||0n);
    }
    restrict.set(z,mask);return mask;
  }
  function indices(z) {
    const A=[];
    while(z){let u=z&-z;A.push(u.toString(2).length-1);z-=u;}
    return A;
  }
  function size(z) {
    let i=0;while(z){z&=z-1n;i++;}return i;
  }
  function menu(g,W,m) {
    const h=inv(g);
    for (const t of W.values()) {
      m&=allowed(mul(h,t));
      if (!m) break;
    }
    return m;
  }
  function star(g,j) {
    const A=new Map([[key(g),g]]);
    for (const p of S[j]){const h=mul(g,F[p]);A.set(key(h),h);}
    return A;
  }
  function pack(W,centers,live,receive) {
    // A callback returning true stops on the first extension. Enumeration
    // callbacks always return false. No node or time cap.
    function dfs(B,todo,set) {
      if (!todo.length)return receive(set.slice().sort(cmp),B);
      let chosen,rank=Infinity;
      for (const entry of todo) {
        const r=size(entry.z);
        if (r<rank||r===rank&&cmp(entry.g,chosen.g)<0){rank=r;chosen=entry;}
      }
      for (const i of indices(chosen.z)) {
        const T=star(chosen.g,i);
        const next=[];
        let possible=true;
        for (const e of todo)if (e!==chosen) {
          const z=menu(e.g,T,e.z);
          if (!z){possible=false;break;}
          next.push({g:e.g,z});
        }
        if (possible) {
          set.push([chosen.g,i]);
          if (dfs(new Map([...B,...T]),next,set))return true;
          set.pop();
        }
      }
      return false;
    }
    const pending=[];
    for(const g of centers) {
      const z=menu(g,W,live);if (!z)return false;
      pending.push({g,z});
    }
    return dfs(W,pending,[]);
  }
  const extend=(i,V,cb)=>pack(star(I,i),S[i].map(q=>F[q]),V,(labels,b)=>
     cb(labels.map(([g,j])=>[ids.get(key(g)),j]).sort(cmp),b));
  const L=[all];
  demand(C.levels.length===5,'Depth count');
  for(const level of C.levels){
    const prev=L[L.length-1];
    const keep=indices(prev).filter(i=>extend(i,prev,()=>true));
    equal(keep,level,'Joint survival');
    L.push(keep.reduce((v,i)=>v|one(i),0n));
  }
  equal(L.map(size),[4000,31,11,7,5,5],'Joint sizes');
  for(const [j,st]of C.slip.entries()) {
    equal(S[j+3998].filter(q=>menu(F[q],star(I,j+3998),all)===0n),st.dead,'Neighbor support');
  }
  const steady=[];
  for(const i of indices(L[5]))extend(i,L[5],a=>{steady.push([i,a]);return false;});
  equal(steady.sort(cmp),C.steady,'Fixed point');
  equal(C.paths,[[71,72],[87,87]],'Two paths');demand(C.target===83,'Target');
  C.paths.forEach(([a,b])=>equal(mul(F[a],F[b]),F[83],'Same placement'));
  // A separate rigid-copy test on the doubled lattice, derived directly
  // from the unit tile. Contacts occupy one or more entire halo faces.
  function checkHalf() {
    const Q=P.flatMap(([x,y,k])=>[[2*x,2*y+1,k],[2*x+1,2*y,k],[2*x+k,2*y+k,k],[2*x+k,2*y+k,1-k]]);
    const outside=halo(Q),poses=candidates(Q);
    demand(Q.length===80&&outside.size===62&&poses.length===664,'Half-grid inputs');
    const rows=new Map(Array.from(outside.keys(),t=>[t,[]])),cols=new Map();
    const conflict=poses.map(()=>new Set());
    poses.forEach(({T},i)=>{
      for (const t of T) {
        const p=key(t);
        if (!cols.has(p))cols.set(p,[]);
        cols.get(p).push(i);
        if (rows.has(p))rows.get(p).push(i);
      }
    });
    for (const L of cols.values())for (const i of L)for (const j of L)conflict[i].add(j);
    const targets=Array.from(rows.keys()),options=Array.from(rows.values());
    const hits=poses.map(({T})=>T.map(t=>targets.indexOf(key(t))).filter(i=>i>=0));
    const busy=new Uint16Array(poses.length),used=new Uint8Array(targets.length),path=[],leaves=[];
    function solve(left) {
      if(!left) {
        const v=path.map(i=>{
          const [a,b,c,d,x,y]=poses[i].g;
          demand(!(x%2||y%2),'A shifted neighbor');
          const j=ids.get(key([a,b,c,d,x/2,y/2]));demand(j!==undefined,'Half-grid pose');return j;
        });
        leaves.push(v.sort((a,b)=>a-b));return;
      }
      let best=Infinity,choices;
      for(let i=0;i<options.length;i++)if(!used[i]){
        let c=0;
        for (const q of options[i])if(!busy[q]&&++c>=best)break;
        if (!c)return;
        if (c<best){best=c;choices=options[i];if (c===1)break;}
      }
      for (const q of choices)if (!busy[q]) {
        path.push(q);
        for (const t of hits[q])used[t]=1;
        for (const j of conflict[q])busy[j]++;
        solve(left-hits[q].length);
        for (const j of conflict[q])busy[j]--;
        for (const t of hits[q])used[t]=0;
        path.pop();
      }
    }
    solve(targets.length);
    equal(leaves.sort(cmp),S.slice(0,3998),'Identical physical stars');
  }
  checkHalf();
  // Two paths in the fixed set terminate at the same physical body but
  // impose disjoint lists of possible star labels.
  const fail=new Set();
  function step(list,q) {
    const next=new Set();
    for(const [i,choices]of steady)if (list.has(i))for(const [j,v]of choices)if(j===q)next.add(v);
    return next;
  }
  for(const i of [3173,3246]){
    const [u,v]=C.paths.map(([p,q])=>step(step(new Set([i]),p),q));
    demand(u.size>0&&v.size>0&&![...u].some(t=>v.has(t)),'No common continuation');
    fail.add(i);
  }
  for(const [i,e]of steady)demand(fail.has(i)||e.some(([p,j])=>fail.has(j)),'Closure of failed states');

  function verifyLayers(layers) {
    equal(layers[0],[I],'Fixed root');
    const occupied=new Map(),V=new Map();
    let gap=null;
    for (const A of layers){
      demand(A.length>0,'Nonempty layer');
      for(const g of A) {
        checkPose(g);
        if (gap) demand(body(g).some(t=>gap.has(key(t))),'Predecessor contact');
        for(const t of body(g)) {
          demand(!occupied.has(key(t)),'Overlap');
          occupied.set(key(t),t);
          for(const p of tri(t))V.set(key(p),p);
        }
      }
      if (gap) for(const t of gap.keys()) demand(occupied.has(t),'Whole halo');
      const edges=perimeter(occupied.values());
      const B=new Map(edges.map(([p,q])=>[key(p),key(q)]));
      demand(B.size===edges.length&&2*V.size===2+occupied.size+edges.length,'Disk Euler or pinch');
      const p=B.keys().next().value;
      let q=p;
      do {const next=B.get(q); demand(B.delete(q),'Boundary cycle');q=next;}while(q!==p);
      demand(!B.size,'Second boundary');
      gap=halo(Array.from(occupied.values()));
    }
    return layers.map(a=>a.length);
  }
  for (let j=0;j<2;j++){
    const rec=E.witness[j];
    equal(rec.shape.slice().sort(cmp),P,'Witness source');
    equal(verifyLayers(rec.layers),[1,6-j,12,20],'Witness size');
    equal(rec.layers[1].map(g=>ids.get(key(g))).sort((a,b)=>a-b),S[j?3975:3173],'Witness root');
  }
  equal(C.roots.map(t=>t.id),indices(L[3]),'All root choices');
  const branches=[],stats={choices:0,prefixes:0,empty:0,pairs:0,products:0};
  function remainder(A,B) {
    return Array.from(A.values()).filter(t=>!B.has(key(t))).sort(cmp);
  }
  for(const row of C.roots) {
    const i=row.id,first=star(I,i),choices=new Map();
    extend(i,L[2],(a,U)=>{demand(!choices.has(key(a)),'Repeated choice');choices.set(key(a),U);return false;});
    for(const z of row.choices) {
      const W=choices.get(key(z.neighbors));demand(choices.delete(key(z.neighbors)),'Unlisted choice');
      const rings=[[I],S[i].map(q=>F[q]).sort(cmp),remainder(W,first)];
      verifyLayers(rings);
      const branch={root:i,rank:++stats.choices,assignment:z.neighbors,rings,leaves:[]};
      branches.push(branch);
      const pending=new Map();
      pack(W,rings[2],L[1],(label,T)=>{demand(!pending.has(key(label)),'Duplicate prefix');pending.set(key(label),T);return false;});
      for(const leaf of z.leaves) {
        const T=pending.get(key(leaf.second));demand(pending.delete(key(leaf.second)),'Unlisted prefix');
        const layers=rings.concat([remainder(T,W)]);
        verifyLayers(layers);
        const state={prefix:++stats.prefixes,layers,labels:leaf.second,arcs:leaf.cut.stars,clashes:[]};
        branch.leaves.push(state);
        for(const [f,menuIDs] of state.arcs) {
          demand(T.has(key(f))&&!W.has(key(f)),'Frontier center');
          equal(indices(menu(f,T,all)),menuIDs,'Exact final menu');
        }
        const hits=leaf.cut.hits;
        if(state.arcs.length===1) {
          stats.empty++;
          equal(state.arcs[0][1],[],'Empty menu');equal(hits,[],'Empty list');continue;
        }
        stats.pairs++;
        demand(state.arcs.length===2,'Pair cut');
        const [[a,X],[b,Y]]=state.arcs;
        demand(X.length*Y.length===hits.length&&hits.length>0,'All products');
        for(const x of X)for(const y of Y) {
          const p=hits[state.clashes.length];
          demand(ints(p,3),'Elementary overlap');
          function owner(g,j) {
            const v=Array.from(star(g,j).values()).filter(t=>body(t).some(c=>!cmp(c,p)));
            demand(v.length===1&&!T.has(key(v[0])),'Collision footprint');
            return v[0];
          }
          const A=owner(a,x),B=owner(b,y);
          demand(cmp(A,B)!==0,'Distinct bodies');
          state.clashes.push({x,y,A,B,p});stats.products++;
        }
      }
      demand(!pending.size,'Omitted prefix');
    }
    demand(!choices.size,'Omitted choice');
  }
  equal(stats,{choices:21,prefixes:16,empty:8,pairs:8,products:39},'Obstruction totals');
  return {stats,P,D,F,S,rows,branches,body,perimeter,tri,apply,mul,verifyLayers};
}
if (typeof module!=="undefined"&&module.exports) module.exports=certify20;

