"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const E=require("./evidence.json"),verify=require("./exact.js"),scenes=require("./view.js");
const G=verify(E),S=scenes(G,E);
console.log("PASS geometry",G.stats,"rows",G.rows);
const leaves=E=>E.cut.roots.flatMap(x=>x.choices.flatMap(y=>y.leaves));
const pair=E=>leaves(E).find(x=>x.cut.stars.length===2);
const single=E=>leaves(E).find(x=>x.cut.stars.length===1);
const attacks={
  source:e=>e.identity.source_pairs=e.identity.source_pairs.slice(3),
  wrongIndex:e=>e.identity.record_one_based=15,
  misorient:e=>e.identity.canonical_vertex_map[1]=0,
  shiftedPose:e=>e.cut.poses[36][4]++,
  missingSlip:e=>e.cut.slip.pop(),
  turnedWedge:e=>e.cut.slip[0].flat[0][1]++,
  brokenBlocker:e=>e.slides[0].trials[0][2]=99,
  badTriangle:e=>e.slides[1].trials[2][3]=[3,5,1],
  missingInterval:e=>e.slides[1].trials.shift(),
  doubleInterval:e=>e.slides[0].trials[0]=e.slides[0].trials[1],
  badStep:e=>e.cut.levels[2].pop(),
  repeatSteady:e=>e.cut.steady.push(e.cut.steady[0]),
  brokenPaths:e=>e.cut.paths[1][1]=72,
  witnessHole:e=>e.witness[0].layers[3].pop(),
  overlap:e=>e.witness[1].layers[1][0]=e.witness[1].layers[1][1],
  fractionalPose:e=>e.witness[0].layers[1][0][4]+=.5,
  missingRoot:e=>e.cut.roots.shift(),
  missingAssignment:e=>e.cut.roots[0].choices.pop(),
  invalidStar:e=>e.cut.roots[0].choices[0].neighbors[0][1]++,
  repeatedPrefix:e=>{const L=e.cut.roots.flatMap(t=>t.choices).find(q=>q.leaves.length).leaves;L.push(L[0]);},
  missingPrefix:e=>e.cut.roots.flatMap(t=>t.choices).find(q=>q.leaves.length).leaves.pop(),
  filledEmpty:e=>single(e).cut.stars[0][1].push(0),
  menu:e=>pair(e).cut.stars[0][1].pop(),
  lostProduct:e=>pair(e).cut.hits.pop(),
  falseOverlap:e=>pair(e).cut.hits[0]=[9999,0,0]
};
for (const [name,damage]of Object.entries(attacks)) {
  const B=JSON.parse(JSON.stringify(E));damage(B);
  assert.throws(()=>verify(B),undefined,name);
}
console.log('PASS',Object.keys(attacks).length,'damaged objects rejected');
function side([x,y,s],[a,b]){
  // Coordinates are hundredths. Inputs after rendering are rounded
  // back to the exact hundredths used to request the illustration.
  a=Math.round(100*a)-x;b=Math.round(100*b)-y;
  return s?a<=100&&b<=100&&a+b>=100:a>=0&&b>=0&&a+b<=100;
}
let checked=0;
const slides=E.slides.flatMap(t=>t.trials);
for(const mode of ['witness','choices','cuts','slides']){
  for (let i=0;i<S.options(mode).length;i++) {
    for (let j=0;j<Math.max(S.child(mode,i).length,1);j++) {
      for (let phase=1;phase<=99;phase+=(mode==='slides'?1:100)) {
        for(const w of [320,736]) {
          const a=S.render(mode,i,j,phase,w);checked++;
          assert.ok(a.title&&a.subtitle&&a.legend.length&&a.detail.length);
          assert.ok(!/(undefined|NaN|Infinity)/.test(a.svg));
          for (const [_,points]of a.svg.matchAll(/points="([^"]+)"/g)) {
            for(const q of points.split(" ")){
              const [x,y]=q.split(',').map(Number);assert.ok(x>=13&&x<=w-13&&y>=13&&y<=505);
            }
          }
          if (mode==='slides'){
            const [g,k,b,[x,y,z]]=slides[i];
            const r=a.marks.find(x=>x.color==='alert').V;
            assert.ok(r.every(t=>side([100*x,100*y,z],t)&&side([100*x,100*y+100*k-phase,z],t)));
            const u=r[0],v=r[1],l=r[2];
            const area=Math.abs((u[0]-v[0])*(u[1]-l[1]));
            assert.equal(Math.round(10000*area),(100-Math.abs(100*k-phase))**2);
          } else if (mode==='cuts'){
            const q=G.branches.flatMap(b=>b.leaves)[i];
            if(q.clashes.length)assert.deepEqual(a.marks.find(t=>t.color==='alert').V,G.tri(q.clashes[j].p));
            else assert.equal(a.marks.filter(t=>t.color==='dangerTint').length,1);
          }
        }
      }
    }
  }
}
console.log("PASS",checked,"scene geometries at two widths");
// Execute the bundled scripts with minimal DOM event and element adapters.
// Actual browser typography and layout do not follow from these tests.
const source=fs.readFileSync(__dirname+'/inspect.html','utf8');
assert.ok(!/\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage)\b/.test(source));
assert.ok(!/<(script|img|link|iframe)[^>]+\b(src|href)=/i.test(source));
const data=source.match(/<script id="records" type="application\/json">([\s\S]*?)<\/script>/)[1];
assert.deepEqual(JSON.parse(data),E);
const code=source.match(/<script>([\s\S]*?)<\/script>/)[1];
class Element {
  constructor(){this.style={};this.events={};this.hidden=false;this.children=[];this.dataset={};}
  setAttribute(k,v){this[k]=v;}
  addEventListener(k,f){this.events[k]=f;}
  append(...V){this.children.push(...V);}
  replaceChildren(...V){this.children=V;}
  getBoundingClientRect(){return {width:720};}
}
const elements=new Map(Array.from(source.matchAll(/\bid="([^"]+)"/g),m=>[m[1],new Element()]));
const by=id=>{assert.ok(elements.has(id),id);return elements.get(id);};
const buttons=Array.from(source.matchAll(/data-mode="([^"]+)"/g),m=>{
 const x=new Element();x.dataset.mode=m[1];return x;
});
const host=by("inspect20");
host.querySelector=s=>by(s.slice(1));
host.querySelectorAll=s=>{assert.equal(s,"nav button");return buttons;};
by("phase").value="50";by("failure").hidden=true;by("records").textContent=data;
vm.runInNewContext(code,{document:{getElementById:by,createElement:()=>new Element()},Option:class{},window:new Element()});
assert.ok(by("failure").hidden,by("failure").textContent);
assert.equal(buttons.length,4);
for(const b of buttons){
  const mode=b.dataset.mode;b.events.click();assert.equal(b['aria-pressed'],"true");
  assert.equal(by('item').children.length,S.options(mode).length);
  for(let i=0;i<by('item').children.length;i++){
    by("item").selectedIndex=i;by("item").events.change();
    const n=S.child(mode,i).length;assert.equal(by('sub').children.length,n);
    for(let j=0;j<Math.max(1,n);j++){
      if(n){by("sub").selectedIndex=j;by("sub").events.change();}
      if(mode==="slides"){by("phase").value="63";by("phase").events.input();}
      const state=S.render(mode,i,j,Number(by("phase").value),720);
      assert.equal(by("caption").textContent,state.title);assert.equal(by("plot").innerHTML,state.svg);
    }
  }
}
console.log("PASS all bundled interaction choices under the DOM adapter");
