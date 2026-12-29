"use strict";
// Presentation only. All coordinates and branch choices below come from
// the recomputed result of certify20. Irrational factors only enter the drawing.
function geometryScenes(G,E) {
  const shape=G.P, boundary=G.perimeter(shape);
  const successors=new Map(boundary.map(([a,b])=>[String(a),b]));
  let p=boundary[0][0];
  const outline=boundary.map(()=>{const q=p;p=successors.get(String(p));return q;});
  const bars=E.slides.flatMap(e=>e.trials.map(t=>[e.vertex,...t]));
  const cuts=G.branches.flatMap(b=>b.leaves.map(q=>({b,q})));
  const same=(x,y)=>String(x)===String(y);
  const fmt=x=>'('+x.join(', ')+')';
  const map=g=>'['+g.join(', ')+']';
  const counts=R=>R.map(H=>H.length).join(' · ');
  const plain=[
    ['root','Center'],['one','First'],['two','Second'],['three','Third']
  ];
  function options(view) {
    if(view==='witness')return ['39 copies · root 3173','38 copies · root 3975'];
    if(view==='slides')return bars.map(([v,g,k,b],i)=>(i+1)+' · v = '+fmt(v)+' · blocker '+b);
    if(view==='choices')return G.branches.map(b=>b.rank+' · root '+b.root+' · '+b.leaves.length+' prefixes');
    return cuts.map(({b,q})=>q.prefix+' · root '+b.root+' · '+(q.clashes.length?q.clashes.length+' collisions':'empty menu'));
  }
  function child(view,index) {
    if(view==='witness')return ['Center only','First corona','Second corona','Third corona'];
    if(view==='slides')return [];
    if(view==='choices')return ['Through layer 2',...G.branches[index].leaves.map(q=>'Prefix '+q.prefix+' · '+counts(q.layers))];
    return cuts[index].q.clashes.map(({x,y},j)=>(j+1)+' · stars '+x+' × '+y);
  }
  function render(view,index,sub,phase,width) {
    const marks=[],detail=[],legend=[];
    let title,subtitle;
    function polygon(V,color,line,stroke=1,special='') {
      marks.push({V,color,line,stroke,special});
    }
    function tile(g,color,line='edge',stroke=1,special='') {
      polygon(outline.map(q=>G.apply(g,q)),color,line,stroke,special);
    }
    function circle(v,r) {marks.push({V:[v],radius:r});}
    function rings(R) {
      for(let j=R.length-1;j>=0;j--)
        for(const g of R[j]) tile(g,plain[j][0]);
      legend.push(...plain.slice(0,R.length));
    }
    if(view==='witness'){
      const R=E.witness[index].layers.slice(0,sub+1);
      const n=R.flat().length;
      rings(R);
      title='Root '+(index?3975:3173)+' · '+n+(n===1?' copy':' copies');
      subtitle='Layer sizes  '+counts(R);
      detail.push(['Occupied unit triangles',String(20*n)],['Prefix topology','Every displayed prefix is a disk.']);
    }else if(view==='choices'){
      const b=G.branches[index],q=b.leaves[sub-1],R=q?q.layers:b.rings;
      title='Assignment '+b.rank+' of 21 · root '+b.root;
      subtitle=q?'Prefix '+q.prefix+' of 16 · layer sizes  '+counts(R):
        (b.leaves.length?b.leaves.length+' compatible third-layer prefixes':'No compatible assignment of neighborhoods to layer 2');
      rings(R);
      detail.push(['First-layer pose → star',b.assignment.map(([g,j])=>g+' → '+j).join('   ')]);
      if(q)detail.push(['Second-layer labels',q.labels.map(([g,j])=>j).join('  ')]);
      else detail.push(['Layer sizes',counts(R)]);
    }else if(view==='slides'){
      const [v,g,k,j,t]=bars[index],f=g.slice();
      f[5]-=phase/100;
      tile([1,0,0,1,0,0],'root');
      for(const b of [22,36])tile(G.F[b],b===j?'a':'two','edge');
      tile(f,'moving','bEdge',2,'dash');
      polygon(G.tri(t),'none','aEdge',1.8);
      const [x,y,d]=t,z=k-phase/100,r=1-Math.abs(z);
      const a=x+d,b=y+d+(d?Math.min(0,z):Math.max(0,z)),u=d?-r:r;
      polygon([[a,b],[a+u,b],[a,b+u]],'alert','ink',0.85);
      marks.push({V:[v],point:true});
      legend.push(['root','Center'],['a','Blocker '+j],['moving','Shifted copy'],['alert','Forced overlap']);
      title='Contact at '+fmt(v)+' · interval '+(index+1)+' of 56';
      subtitle='The red triangle alone has '+(100*r*r).toFixed(2)+'% of a unit triangle’s area.';
      detail.push(['Blocker '+j,map(G.F[j])],['At offset zero',map(g)],['Common endpoint triangle',fmt(t)+' at k = '+k],
        ['All 0 < s < 1','The tile moves by −s(0, 1). The common area is at least (1 − |'+k+' − s|)² unit triangles.']);
    }else{
      const {b,q}=cuts[index],a=q.arcs[0],z=q.arcs[1];
      rings(q.layers);
      title='Prefix '+q.prefix+' of 16 · assignment '+b.rank+' · root '+b.root;
      if(z) {
        const u=q.clashes[sub];
        tile(a[0],'aTint','aEdge',2.1);
        tile(z[0],'bTint','bEdge',2.1,'dash');
        tile(u.A,'a','aEdge',1.8);
        tile(u.B,'moving','bEdge',1.8,'dash');
        polygon(G.tri(u.p),'alert','ink',1);
        const ctr=G.tri(u.p).reduce(([x,y],[r,s])=>[x+r/3,y+s/3],[0,0]);
        circle(ctr,1.14);
        legend.splice(0,legend.length,['two','Prefix'],['a','A · solid'],['moving','B · dashed'],['alert','Shared cell']);
        subtitle='Both proposed copies occupy the unit triangle '+fmt(u.p)+'.';
        detail.push(['Center A',map(a[0])+'   →   '+a[1].join(', ')],
                    ['Center B',map(z[0])+'   →   '+z[1].join(', ')],
                    ['Required by '+u.x,map(u.A)],['Required by '+u.y,map(u.B)]);
      } else {
        tile(a[0],'dangerTint','alert',2.6);
        legend.splice(0,legend.length,['two','Prefix'],['dangerTint','Blocked center']);
        subtitle='The outlined center has no compatible first neighborhood.';
        detail.push(['Blocked center',map(a[0])],['Surviving choices','0 of 4,000, including both formal half-plane states.']);
      }
    }
    const xy=([x,y])=>[x+y/2,-Math.sqrt(3)*y/2];
    const V=marks.flatMap(m=>m.V.map(xy)),xs=V.map(p=>p[0]),ys=V.map(p=>p[1]);
    const x0=Math.min(...xs),y0=Math.min(...ys),dx=Math.max(...xs)-x0,dy=Math.max(...ys)-y0;
    const pad=16,s=Math.min((width-2*pad)/dx,485/dy),h=Math.ceil(dy*s+2*pad);
    const project=p=>{const [x,y]=xy(p);return [width/2+s*(x-x0-dx/2),h/2+s*(y-y0-dy/2)];};
    const paint=c=>c==='none'?'none':'var(--'+c+')';
    const pieces=marks.map(m=>{
      const P=m.V.map(project);
      if (m.point||m.radius) {
        const r=m.point?4.5:Math.max(8,m.radius*s);
        return '<circle cx="'+P[0][0]+'" cy="'+P[0][1]+'" r="'+r+'" stroke="'+paint(m.point?'canvas':'alert')+'" stroke-width="1.6" fill="'+paint(m.point?'ink':'none')+'"/>';
      }
      return '<polygon points="'+P.map(q=>q.map(x=>x.toFixed(3)).join(',')).join(' ')+'" stroke-width="'+m.stroke+'" stroke-linejoin="round" fill="'+paint(m.color)+'" stroke="'+paint(m.line)+'"'+(m.special==='dash'?' stroke-dasharray="5 2.8"':'')+'/>';
    });
    const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+h+'" viewBox="0 0 '+width+' '+h+'" role="img" aria-label="'+title+'">'+pieces.join('')+'</svg>';
    return {title,subtitle,svg,marks,legend,detail};
  }
  return {options,child,render};
}
if(typeof module!=='undefined'&&module.exports)module.exports=geometryScenes;

