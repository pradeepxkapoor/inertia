'use strict';
// A photograph can be examined without changing the movie's playhead.
// Each entry holds an edit number, a return shot and three points in the
// full plate. Coordinates are percentages, the last value is the fit ratio.
(()=>{
  const shots=[
    [0,900,[['Crankshaft',41.3,79.7,6],['Exhausts',57.2,20.5,6],['Wire wheel',83.4,14.8,5]]],
    [0,258,[['Grille',17,40,6],['Crankshaft',40,48,6],['Clutch plates',56,76,5]]],
    [0,628,[['Wake',26,78,5],['Timing gear',55.2,47,6],['Headlamp',66.7,45.3,6]]],
    [1,720,[['Marigold',34,68,2.7],['Thermometer',49.7,43,2.35],['Poppy',65,35,2.35]]],
    [2,720,[['Lamp lead',44.8,76.5,5],['Bulb',52.35,55.5,5],['Fluted glass',59,41,5]]],
    [5,0,[['Cockpit',18,57,5],['Front axle',39,69,5],['Wire spokes',63,69,6]]],
    [5,1140,[['Bugatti',20,52,4],['Radiator',48,51,5],['Mercedes',66,54,4]]]
  ];
  const spans=[
    [[180,516,1],[564,900,2],[900,1356,0]],
    [[576,720,1],[720,816,3],[816,912,1]],
    [[576,720,2],[720,816,4],[816,912,2]],
    [[1324,1804,1],[1804,2016,0]],
    [[1316,1804,2],[1804,2016,0]],
    [[0,180,5],[1140,1260,6]]
  ];
  const glass=$('glass'),stage=$('glassStage'),inspect=$('inspect');
  const W=7680,H=3240;
  let index=0,player=false,restart=false,stamp=0,detail=-1;
  let scale=1,fit=1,cx=W/2,cy=H/2,sx=0,sy=0;
  let pic,points=new Map(),moved=false,down;
  const clamp=(a,b,x)=>Math.max(a,Math.min(b,x));
  const native=()=>1/(window.devicePixelRatio||1);
  const limit=()=>Math.max(fit,2*native());
  function paint(){
    const w=stage.clientWidth,h=stage.clientHeight;
    const ex=Math.min(W,w/scale)/2,ey=Math.min(H,h/scale)/2;
    cx=clamp(ex,W-ex,cx);cy=clamp(ey,H-ey,cy);
    sx=w/2-cx*scale;sy=h/2-cy*scale;
    pic.style.width=(W*scale)+'px';
    pic.style.height=(H*scale)+'px';
    pic.style.transform='translate('+sx+'px,'+sy+'px)';
    $('glassLevel').textContent=Math.round(100*scale/native())+'%';
    $('glassMinus').disabled=scale<=fit+.00001;
    $('glassPlus').disabled=scale>=limit()-.00001;
    stage.toggleAttribute('data-zoomed',scale>fit+.00001);
    Array.from($('details').children).forEach((el,i)=>el.setAttribute('aria-pressed',i===detail));
  }
  function resize(){
    if(!glass.open)return;
    const ratio=scale/fit;
    fit=Math.min(stage.clientWidth/W,stage.clientHeight/H);
    scale=clamp(fit,limit(),fit*ratio);
    paint();
  }
  function zoom(to,x=stage.clientWidth/2,y=stage.clientHeight/2){
    const z=clamp(fit,limit(),to);
    cx+=(x-stage.clientWidth/2)*(1/scale-1/z);
    cy+=(y-stage.clientHeight/2)*(1/scale-1/z);
    detail=-1;scale=z;paint();
  }
  function aim(x,y,z){
    cx=x*W;cy=y*H;scale=clamp(fit,limit(),z);paint();
  }
  function show(i,fromPlayer=false,position=null){
    if(glass.open)return;
    const token=++stamp;
    index=i;player=fromPlayer;detail=-1;
    restart=player&&!v.paused;
    if(player)v.pause();
    const [key,title,,,alt]=prints[i];
    $('glassTitle').textContent=title;
    $('glassState').textContent='Loading print';
    $('watchShot').hidden=player;
    $('glassExit').querySelector('span').textContent=player?'Back to film':'Close';
    $('details').replaceChildren(...shots[i][2].map(([text,x,y,z],j)=>{
      const b=document.createElement('button');
      b.textContent=text;
      b.onclick=()=>{detail=j;aim(x/100,y/100,Math.min(native(),fit*z))};
      return b;
    }));
    pic=new Image();pic.src='Inertia-'+key+'.jpg';pic.alt=alt;
    stage.replaceChildren(pic);
    cx=W/2;cy=H/2;scale=fit=1;
    glass.showModal();
    stage.focus({preventScroll:true});
    resize();
    if(position)aim(position.x,position.y,Math.min(native(),fit*2.5));
    const original=new Image();
    original.alt=alt;
    // Keep the preview and the current crop while the PNG is decoded.
    // A completed file read can precede the first drawable frame by a second.
    original.decoding='sync';
    original.onload=async()=>{
      if(token!==stamp||!glass.open)return;
      try{
        if(original.decode)await original.decode();
      }catch{
        if(token===stamp&&glass.open)$('glassState').textContent='Preview only';
        return;
      }
      if(token!==stamp||!glass.open)return;
      pic=original;stage.replaceChildren(pic);
      $('glassState').textContent=pic.naturalWidth+' × '+pic.naturalHeight;
      paint();
    };
    original.onerror=()=>{if(token===stamp)$('glassState').textContent='Preview only'};
    original.src='Prints/Inertia-'+key+'.png';
  }
  $('full').addEventListener('click',ev=>{
    if(ev.metaKey||ev.ctrlKey||ev.altKey||ev.shiftKey)return;
    ev.preventDefault();
    const b=$('full').getBoundingClientRect();
    show(selected,false,ev.detail?{x:(ev.clientX-b.left)/b.width,y:(ev.clientY-b.top)/b.height}:null);
  });
  $('watchShot').onclick=()=>{
    const [film,frame]=shots[index];
    glass.close();
    screen(film,false,frame);
  };
  $('glassExit').onclick=()=>glass.close();
  glass.addEventListener('close',()=>{
    stamp++;points.clear();stage.replaceChildren();pic=null;
    if(player&&dialog.open){
      v.focus({preventScroll:true});
      if(restart)v.play().catch(()=>{});
    }
    restart=false;player=false;
  });
  $('glassFit').onclick=()=>zoom(fit);
  $('actual').onclick=()=>zoom(native());
  $('glassMinus').onclick=()=>zoom(scale/1.55);
  $('glassPlus').onclick=()=>zoom(scale*1.55);
  window.addEventListener('resize',resize);
  const local=e=>{
    const r=stage.getBoundingClientRect();
    return {x:e.clientX-r.left,y:e.clientY-r.top};
  };
  const apart=(a,b)=>Math.max(1,Math.hypot(a.x-b.x,a.y-b.y));
  stage.addEventListener('wheel',e=>{
    if(!glass.open||e.ctrlKey&&e.deltaMode!==0)return;
    e.preventDefault();
    const p=local(e);
    zoom(scale*Math.exp(-clamp(-200,200,e.deltaY*(e.deltaMode?16:1))*.0029),p.x,p.y);
  },{passive:false});
  stage.onpointerdown=e=>{
    if(e.button||points.size>=2)return;
    down=local(e);moved=points.size>0;
    points.set(e.pointerId,down);stage.setPointerCapture(e.pointerId);
  };
  stage.onpointermove=e=>{
    if(!points.has(e.pointerId))return;
    const p=local(e),old=points.get(e.pointerId);
    if(!moved&&apart(down,p)<4)return;
    moved=true;detail=-1;
    if(points.size===2){
      const other=Array.from(points.values()).find(q=>q!==old);
      const mx=(old.x+other.x)/2,my=(old.y+other.y)/2;
      const z=clamp(fit,limit(),scale*apart(p,other)/apart(old,other));
      cx=(mx-sx)/scale+(stage.clientWidth-p.x-other.x)*.5/z;
      cy=(my-sy)/scale+(stage.clientHeight-p.y-other.y)*.5/z;
      scale=z;
    }else{
      cx+=(old.x-p.x)/scale;cy+=(old.y-p.y)/scale;
    }
    points.set(e.pointerId,p);paint();
  };
  stage.onpointerup=e=>{
    if(!points.has(e.pointerId))return;
    const p=local(e);
    points.delete(e.pointerId);
    if(moved||points.size||apart(down,p)>5)return;
    if(scale>=native()-.0001)zoom(fit);
    else zoom(Math.min(native(),scale*2.5),p.x,p.y);
  };
  stage.onlostpointercapture=stage.onpointercancel=e=>{moved=true;points.delete(e.pointerId)};
  glass.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    const k=e.key;
    if(k==='+'||k==='=')zoom(scale*1.55);
    else if(k==='-')zoom(scale/1.55);
    else if(k==='0')zoom(fit);
    else if(k==='1')zoom(native());
    else if(e.code==='KeyZ')glass.close();
    else if(['ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(k)){
      const d=(e.shiftKey?160:55)/scale;
      cx+=d*((k==='ArrowRight')-(k==='ArrowLeft'));
      cy+=d*((k==='ArrowDown')-(k==='ArrowUp'));
      detail=-1;paint();
    }else return;
    e.preventDefault();
  });
  function match(){
    if(!dialog.open||current<0||!v.readyState||v.ended)return;
    const frame=Math.floor(v.currentTime*24+.00001);
    return spans[current].find(([a,b])=>frame>=a&&frame<b)?.[2];
  }
  function visible(){
    const n=match();
    inspect.hidden=!v.paused||n===undefined;
    if(!inspect.hidden)inspect.title='Inspect 8K photograph · '+prints[n][1]+' (Z)';
  }
  ['pause','play','timeupdate','seeked','emptied','ended'].forEach(name=>v.addEventListener(name,visible));
  inspect.onclick=()=>{const n=match();if(n!==undefined)show(n,true)};
  dialog.addEventListener('keydown',e=>{
    if(e.code!=='KeyZ'||e.repeat||e.target===jump||e.metaKey||e.ctrlKey||e.altKey)return;
    const n=match();
    if(n===undefined)return;
    e.preventDefault();show(n,true);
  });
})();
