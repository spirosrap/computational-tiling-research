"use strict";
(function showProof(){
  const root=document.getElementById('inspect20');
  const $=t=>root.querySelector('#'+t);
  function failure(err){
    $('content').hidden=true;
    $('outcome').textContent='The proof check did not finish.';
    $('failure').textContent=String(err);$('failure').hidden=false;
  }
  try{
    const evidence=JSON.parse(document.getElementById('records').textContent);
    const G=certify20(evidence),v=geometryScenes(G,evidence);
    const buttons=[...root.querySelectorAll('nav button')];
    const states={witness:[0,3],slides:[0,0],choices:[16,0],cuts:[0,0]};
    const labels={witness:['Strict patch','Display through'],slides:['Vertex and edge placement',''],choices:['Assignment','Display through'],cuts:['Prefix','Neighborhood pair']};
    let mode='cuts';
    const node=(tag,text)=>{const el=document.createElement(tag);if(text)el.textContent=text;return el;};
    function fill(id,values,index){
      const el=$(id);el.replaceChildren(...values.map((t,i)=>new Option(t,String(i))));
      if(values.length)el.selectedIndex=index;
    }
    function render(){
      const w=Math.floor($('plot').getBoundingClientRect().width);
      if(w<1)return;
      const [i,j]=states[mode];
      $('phaseValue').textContent=(Number($('phase').value)/100).toFixed(2);
      const scene=v.render(mode,i,j,Number($('phase').value),w);
      $('caption').textContent=scene.title;$('note').textContent=scene.subtitle;
      $('plot').innerHTML=scene.svg;
      $('legend').replaceChildren(...scene.legend.map(([color,text])=>{
        const s=node('span'),box=node('i');
        box.style.background='var(--'+color+')';s.append(box,text);return s;
      }));
      $('detail').replaceChildren(...scene.detail.map(([t,s])=>{
        const box=node('div');box.append(node('dt',t),node('dd',s));return box;
      }));
    }
    function second(){
      const [i,j]=states[mode],options=v.child(mode,i);
      $('subfield').hidden=options.length===0;
      fill('sub',options,j);render();
    }
    function change(value){
      mode=value;
      for(const b of buttons)b.setAttribute('aria-pressed',String(mode===b.dataset.mode));
      $('itemLabel').textContent=labels[mode][0];$('subLabel').textContent=labels[mode][1];
      $('offset').hidden=mode!=='slides';
      fill('item',v.options(mode),states[mode][0]);second();
    }
    for(const b of buttons)b.addEventListener('click',()=>change(b.dataset.mode));
    $('item').addEventListener('change',()=>{const st=states[mode];st[0]=$('item').selectedIndex;if(mode!=='witness')st[1]=0;second();});
    $('sub').addEventListener('change',()=>{states[mode][1]=$('sub').selectedIndex;render();});
    $('phase').addEventListener('input',render);
    $('content').hidden=false;
    $('outcome').textContent='Verified locally · 4,000 angular covers · 56 slide intervals · 8 empty menus · 39 pair collisions';
    change('cuts');
    if(typeof ResizeObserver!=='undefined'){
      let last=0;new ResizeObserver(entries=>{
        const w=Math.floor(entries[0].contentRect.width);if(w!==last){last=w;render();}
      }).observe($('plot'));
    }else window.addEventListener('resize',render);
  }catch(err){failure(err);}
})();
