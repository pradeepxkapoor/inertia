/* One time sample, 81 different optical centres. No optical flow. */
(()=>{
 const dialog=$('arc'), track=$('heading'), view=$('view'), ctx=view.getContext('2d',{alpha:false});
 const end=+track.max, half=end/2;
 let current=half,shown=-1,drag=null,token=0,session=0,arc=14,source='';
 const cache=new Map();
 function fetchView(n){
   if(n<0||n>end||cache.has(n))return;
   const im=new Image(),thisSession=session;
   cache.set(n,im);im.decoding='async';
   im.onload=()=>{
      if(!dialog.open||thisSession!==session)return;
      if(shown<0||Math.abs(n-current)<Math.abs(shown-current))draw(n,im);
   };
   im.onerror=()=>{if(session===thisSession&&n===current)$('degree').value='Missing file'};
   im.src=source+String(n).padStart(4,'0')+'.jpg';
 }
 function draw(n,im){
   if(!im?.naturalWidth||shown===n)return;
   if(view.width!==im.naturalWidth||view.height!==im.naturalHeight){
     view.width=im.naturalWidth;view.height=im.naturalHeight;
   }
   ctx.drawImage(im,0,0);shown=n;view.dataset.position=String(n);
 }
 function refresh(){
   token=0;
   const n=current;
   if(!dialog.open)return;
   for(const [j,im] of cache){
     if(Math.abs(j-n)>7){im.onload=null;im.onerror=null;cache.delete(j)}
   }
   fetchView(n);draw(n,cache.get(n));
   for(let d=1;d<=3;d++){fetchView(n-d);fetchView(n+d)}
 }
 function set(n){
   n=current=Math.round(Math.min(end,Math.max(0,n)));
   track.value=n;
   track.style.setProperty('--pct',100*n/end+'%');
   const degrees=(n-half)*arc/half;
   const label=(degrees>0?'+':'')+degrees.toFixed(2)+'°';
   $('degree').value=label;track.setAttribute('aria-valuetext',label);
   if(!token)token=requestAnimationFrame(refresh);
 }
 $('walk').onclick=()=>{
   v.pause();
   const m=films[active];
   $('arcTitle').textContent=m.name+'   /   FR '+m.frozen;
   arc=m.arc;source='Angles/'+m.slug+'/';
   dialog.showModal();set(half);track.focus({preventScroll:true});
 };
 $('arcClose').onclick=()=>dialog.close();
 $('left').onclick=()=>set(current-1);$('right').onclick=()=>set(current+1);
 $('centre').onclick=()=>set(half);
 track.oninput=()=>set(+track.value);
 view.onpointerdown=e=>{view.setPointerCapture(e.pointerId);drag=[e.clientX,current,e.pointerId]};
 view.onpointermove=e=>{if(drag&&drag[2]===e.pointerId)set(drag[1]+(e.clientX-drag[0])*end/Math.min(1250,view.clientWidth*.83))};
 view.onpointerup=view.onpointercancel=()=>{drag=null};
 view.ondblclick=()=>set(half);
 dialog.onkeydown=e=>{
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
     e.preventDefault();set(current+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?5:1));
   }
   if(e.key==='Home'){e.preventDefault();set(0)}
   if(e.key==='End'){e.preventDefault();set(end)}
 };
 dialog.onclose=()=>{
    session++;cache.clear();shown=-1;drag=null;
    ctx.clearRect(0,0,view.width,view.height);delete view.dataset.position;
 };
})();
