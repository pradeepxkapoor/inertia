'use strict';
const $=id=>document.getElementById(id);
const v=$('reel'),dialog=$('theater'),jump=$('jump');
const icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
const cards=[
  ['Tangent','Inertia-Bloom.jpg','No. 8 races straight ahead. Its engine takes the hairpin through a field of poppies.','Bugatti Type 35B'],
  ['The Braking Distance','Inertia-Tide.jpg','A red Mercedes slides across a flooded sandbar. As the wave curls over, the bonnet takes flight.','Mercedes-Benz 300 SLR'],
  ['Tangent','Tangent-Bench.jpg','Watch eight pistons and 24 valves at work, then follow the first bare road through to the final rush of petals.','Bugatti Type 35B'],
  ['The Braking Distance','The-Braking-Distance-Bench.jpg','Follow the body through 25 cross sections, see the fix for a wobbling wheel and watch the spray build up around the tyres.','Mercedes-Benz 300 SLR']
];
const pad=x=>String(x).padStart(2,'0');
const seconds=f=>pad(Math.floor(f/1440))+':'+pad(Math.floor(f/24)%60);
for(let n=1;n<=cards.length;n++){
  const [title,img,synopsis,car]=cards[n-1],item=reels[n],blue=n%2===1,isFilm=n<3;
  const anchor=isFilm?'trailers':'process';
  let card=document.createElement('article');
  card.className='entry '+(blue?'blue':'silver');
  let file=item.file+'.mp4';
  let label=isFilm?'showcase':'VFX breakdown';
  card.innerHTML='<button class="view" data-play="'+n+'" aria-label="Play '+title+' '+label+'">'
    +'<span class="window"><img alt="" loading="lazy" src="'+img+'"><span class="round">'+icon('tri')+'</span></span>'
    +'<span class="card-title"><span class="index">'+(blue?'01':'02')+'</span>'+title+'<span class="duration">'+seconds(item.frames)+'</span></span></button>'
    +'<p>'+synopsis+'</p><div class="line links">'+(isFilm?
      '<a href="INERTIA.html#'+(blue?'tangent':'braking')+'" aria-label="Explore '+car+'">'+car+icon('arrow')+'</a>':
      '<button class="compare" aria-label="Compare takes from '+title+'">Compare takes ↔</button>')
    +'<a href="'+file+'" download aria-label="Download '+title+' '+label+'">Download MP4'+icon('dl')+'</a></div>';
  $(anchor).appendChild(card);
  if(!isFilm)card.querySelector('.compare').onclick=()=>compare(blue,title);
}
let current=-1,chain=false,serial=0;
function screen(n,continuous=false,at=0){
  const request=++serial;
  const cut=reels[n];
  chain=continuous;
  current=n;
  $('missing').hidden=true;
  $('playing').textContent=cut.title;
  v.setAttribute('aria-label',cut.title);
  $('save').href=$('direct').href=cut.file+'.mp4';
  v.poster=cut.file+'.jpg';
  jump.replaceChildren(...cut.chapters.map(([f,label])=>new Option(seconds(f)+'   '+label,String(f))));
  $('forward').innerHTML=(n===reels.length-1?'Main film':'Next film')+icon('arrow');
  $('forward').title=reels[(n+1)%reels.length].title;
  if(!dialog.open)dialog.showModal();
  v.src=cut.file+'.mp4';
  if(at>0)v.currentTime=at/24;
  v.focus({preventScroll:true});
  v.play().catch(e=>{
    if(serial===request&&dialog.open&&v.error)$('missing').hidden=false;
  });
}
function dismiss(){
  serial++;
  chain=false;
  v.pause();
  v.removeAttribute('src');
  v.removeAttribute('poster');
  current=-1;
  v.load();
}
v.addEventListener('error',()=>{if(current>=0&&v.hasAttribute('src'))$('missing').hidden=false});
dialog.addEventListener('close',dismiss);
$('dismiss').onclick=()=>dialog.close();
$('playAll').onclick=()=>screen(0,true);
document.querySelectorAll('[data-play]').forEach(btn=>btn.onclick=()=>screen(+btn.dataset.play));
v.addEventListener('ended',()=>{
  if(chain&&current>=0&&current<reels.length-1)screen(current+1,true);
  else chain=false;
});
$('forward').onclick=()=>screen((current+1)%reels.length,chain);
jump.onchange=()=>{v.currentTime=Number(jump.value)/24};
function highlight(){
  if(current<0||document.activeElement===jump)return;
  const n=reels[current].chapters.filter(([f])=>f<=v.currentTime*24+.001).length;
  jump.selectedIndex=Math.max(0,n-1);
}
v.addEventListener('timeupdate',highlight);
jump.addEventListener('blur',highlight);
dialog.addEventListener('keydown',event=>{
  if(event.altKey||event.ctrlKey||event.metaKey||event.target===jump||event.target===v)return;
  if(event.code==='KeyM')v.muted=!v.muted;
  if(event.code==='KeyF')v.requestFullscreen?.().catch(()=>{});
  if(event.code==='Space'&&event.target===dialog){event.preventDefault();v.paused?v.play():v.pause()}
});
document.addEventListener('keydown',event=>{
  if(dialog.open||event.altKey||event.ctrlKey||event.metaKey||event.target!==document.body)return;
  if(event.code==='KeyL')screen(0);
});

const proof=$('proof'),picture=$('comparison'),scrub=$('scrub');
let pair=0,film,buttons=[];
function divide(value){
  scrub.value=Math.max(0,Math.min(1000,Math.round(value)));
  picture.style.setProperty('--split',scrub.value/10+'%');
  scrub.setAttribute('aria-valuetext',Math.round(scrub.value/10)+'% earlier take');
}
function magnify(on){
  picture.classList.toggle('close',on);
  $('magnify').setAttribute('aria-pressed',on);
  $('magnify').textContent=on?'Fit −':'Detail +';
}
function showPair(i){
  pair=i;
  const [id,a,b,first,last,[cx,cy]]=studiesInProgress[film][i];
  picture.style.setProperty('--centre',cx+'% '+cy+'%');
  for(let [where,num,label,pos] of [['earlier',a,first,'aEnd'],['later',b,last,'bEnd']]){
    $(where).src='Takes/'+film+'/'+pad(num)+'.png';
    $(where).alt=id+' — '+label;
    $(pos).querySelector('b').textContent=typeof num==='number'?'Take '+pad(num):(where==='earlier'?'Location test':'Revised take');
    $(pos).querySelector('span').textContent=label;
  }
  buttons.forEach((b,n)=>{b.classList.toggle('active',i===n);b.setAttribute('aria-pressed',i===n)});
  magnify(false);
  divide(500);
}
function compare(blue,title){
  film=blue?'tangent':'braking';
  proof.className=blue?'blue':'silver';
  $('comparisonTitle').textContent=title;
  buttons=studiesInProgress[film].map(([tag],i)=>{
    const b=document.createElement('button');
    b.textContent=tag;
    b.onclick=()=>showPair(i);
    return b;
  });
  $('versions').replaceChildren(...buttons);
  showPair(0);
  proof.showModal();
  scrub.focus({preventScroll:true});
}
$('exitProof').onclick=()=>proof.close();
$('aEnd').onclick=()=>divide(1000);
$('bEnd').onclick=()=>divide(0);
$('magnify').onclick=()=>magnify(!picture.classList.contains('close'));
scrub.oninput=()=>divide(scrub.value);
let handle=null;
function place(e){
  const q=picture.getBoundingClientRect();
  divide(1000*(e.clientX-q.left)/q.width);
}
picture.onpointerdown=e=>{
  if(e.button||handle!==null)return;
  handle=e.pointerId;
  picture.setPointerCapture(handle);
  place(e);
};
picture.onpointermove=e=>{if(e.pointerId===handle)place(e)};
picture.onlostpointercapture=picture.onpointercancel=()=>{handle=null};
proof.onclose=()=>{handle=null};
proof.addEventListener('keydown',e=>{
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
    e.preventDefault();
    divide(+scrub.value+(e.key==='ArrowRight'?1:-1)*(e.shiftKey?100:15));
  }
});

const prints=[
 ['Crossing','The crossing','Two roads, 4.88 metres apart.','Inertia-Crossing','Red and blue racers on opposing roads at sunset.'],
 ['Bloom','The fork','The Bugatti and its engine take separate roads.','Tangent-Bloom','A blue car and its airborne engine seen from above a bend lined with flowers.'],
 ['Tide','High water','No. 17 crosses the last strip of sand before the wave breaks.','The-Braking-Distance-Tide','An airborne red bonnet and a curling wave reflected in wet sand.'],
 ['Poppy','The catch','Two flower heads catch on the radiator thermometer.','Tangent-Bloom','A red poppy and an orange flower snagged in the chrome dial.'],
 ['Filament','Through the glass','A headlamp hangs in the spray ahead of the engine.','The-Braking-Distance-Tide','A glass headlamp, a piston and a cloud of spray.'],
 ['Grid','The grid','The two cars before the start.','Inertia-Studio','The silver Mercedes and the blue Bugatti on a black soundstage.'],
 ['Release','Release','One exposure of both engines in flight.','Inertia-Studio','Both engines suspended between the two bodies.']
];
let selected=0;
const strip=prints.map(([key,title,desc,file,alt],n)=>{
  const choice=document.createElement('button'),pic=new Image();
  choice.type='button';
  choice.setAttribute('aria-label',title);
  choice.onclick=()=>selectPrint(n);
  pic.loading='lazy';
  pic.src='Inertia-'+key+'.jpg';
  pic.alt='';
  choice.appendChild(pic);
  $('thumbs').appendChild(choice);
  return choice;
});
function selectPrint(j){
  selected=(j+prints.length)%prints.length;
  const [key,title,desc,file,alt]=prints[selected];
  $('position').textContent=pad(selected+1)+' / '+pad(prints.length);
  $('caption').textContent=title;
  $('description').textContent=desc;
  $('photograph').alt=alt;
  $('photograph').src='Inertia-'+key+'.jpg';
  $('plateDownload').href=$('full').href='Prints/Inertia-'+key+'.png';
  $('sceneDownload').href='Scenes/'+file+'.blend';
  strip.forEach((el,i)=>el.setAttribute('aria-pressed',selected===i));
}
$('previousPrint').onclick=()=>selectPrint(selected-1);
$('nextPrint').onclick=()=>selectPrint(selected+1);
$('photographs').addEventListener('keydown',event=>{
  if(!['ArrowLeft','ArrowRight'].includes(event.key)||event.ctrlKey||event.metaKey||event.altKey)return;
  event.preventDefault();
  selectPrint(selected+(event.key==='ArrowLeft'?-1:1));
  if(strip.includes(event.target))strip[selected].focus({preventScroll:true});
});
selectPrint(0);
