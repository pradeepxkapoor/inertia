'use strict';
// Both views are encoded on one frame clock. The view changes with a crop.
(()=>{
  const shots=[
    ['Bloom',168,96,'Overhead','Close-up','At frame 221, the poppy stem catches on the nickel clip. The marigold follows at 232.'],
    ['Tide',168,96,'Wide','Close-up','Follow the wet headlamp through the machinery. Watch its path across the mouth of the wave.'],
    ['Crossing',1256,100,'No. 8','No. 17','The two chassis pass at frame 1300. Each camera stays with its own car.']
  ];
  const id=k=>document.getElementById(k);
  const box=id('lenses'),stage=id('lensScreen'),video=id('twins'),scrub=id('frameSeek');
  const sceneButtons=[...id('cameraChoices').children],types=[...id('lensTypes').children];
  const action=id('transport'),out=id('frameNumber');
  const views=['a','b','both'];
  let shot=0,mode=2,raf=0,request=0;
  const local=()=>Math.max(0,Math.min(shots[shot][2]-1,Math.floor(video.currentTime*24+.0001)));
  function display(f){
    scrub.value=f;
    out.value='Frame '+String(shots[shot][1]+f);
    scrub.setAttribute('aria-valuetext',out.value);
  }
  function sync(){
    if(!box.open||video.paused)return;
    const f=local();
    if(+scrub.value!==f)display(f);
    raf=requestAnimationFrame(sync);
  }
  function pause(){
    video.pause();
    action.textContent='Play';
    cancelAnimationFrame(raf);
  }
  function play(){
    const stamp=request;
    if(!box.open||!video.hasAttribute('src'))return;
    video.play().catch(()=>{if(stamp===request&&video.error)id('lensMissing').hidden=false});
  }
  function toggle(){if(video.paused)play();else pause()}
  function move(f){
    pause();
    f=Math.max(0,Math.min(shots[shot][2]-1,f));
    display(f);
    if(video.readyState>=1)video.currentTime=(f+.20)/24;
  }
  function lens(i){
    mode=i;
    stage.dataset.view=views[i];
    types.forEach((btn,k)=>btn.setAttribute('aria-pressed',k===i));
    const labels=shots[shot].slice(3,5);
    video.setAttribute('aria-label',sceneButtons[shot].textContent+' / '+(mode===2?labels.join(' and '):labels[mode]));
  }
  function load(i){
    request++;
    pause();
    shot=i;
    const [key,start,length,a,b,note]=shots[i];
    types[0].textContent=a;
    types[1].textContent=b;
    sceneButtons.forEach((btn,k)=>btn.setAttribute('aria-pressed',i===k));
    id('camHint').textContent=note;
    id('lensMissing').hidden=true;
    lens(mode);
    scrub.max=length-1;
    display(0);
    video.muted=true;
    video.src='Cameras/'+key+'.mp4';
    play();
  }
  function enter(){
    box.showModal();
    mode=2;
    load(0);
    action.focus({preventScroll:true});
  }
  id('seeCameras').onclick=id('lensPhoto').onclick=enter;
  id('closeLens').onclick=()=>box.close();
  box.addEventListener('close',()=>{
    request++;
    pause();
    video.removeAttribute('src');
    video.load();
  });
  sceneButtons.forEach((b,i)=>b.onclick=()=>load(i));
  types.forEach((b,i)=>b.onclick=()=>lens(i));
  id('backFrame').onclick=()=>move(+scrub.value-1);
  id('nextFrame').onclick=()=>move(+scrub.value+1);
  scrub.oninput=()=>move(+scrub.value);
  action.onclick=toggle;
  stage.onclick=()=>lens((mode+1)%3);
  video.onplaying=()=>{
    action.textContent='Pause';
    cancelAnimationFrame(raf);
    sync();
  };
  video.onpause=()=>{if(video.paused)action.textContent='Play'};
  video.onloadedmetadata=()=>{if(video.paused&&+scrub.value>0)move(+scrub.value)};
  video.onerror=()=>{if(box.open&&video.hasAttribute('src')&&video.error)id('lensMissing').hidden=false};
  box.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey)return;
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();
      move(+scrub.value+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?12:1));
    }else if(e.code==='Space'){
      e.preventDefault();if(!e.repeat)toggle();
    }else if(e.code==='KeyC'){
      e.preventDefault();lens((mode+1)%3);
    }else if(['Digit1','Digit2','Digit3'].includes(e.code)){
      e.preventDefault();lens(+e.code.slice(-1)-1);
    }
  });
})();
