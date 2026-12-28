'use strict';
// A short viewing note sits beside each page. The text view follows the artwork.
const notes=[
  ['How we made INERTIA','Watch the two cars closely. The blue one races straight ahead as its engine takes a bend. The red one puts itself back together before the wave breaks.'],
  ['From ribs to a racing car','Look at the curve above the rear wheel. You can follow it from a few thin lines in the first picture to a silver highlight in the last.'],
  ['A clock inside the engine','Follow one piston from the top of its stroke and back again. The lower shaft has made a whole turn. The upper one is only halfway round.'],
  ['The shot we almost lost','Look between the blue panel and the first piston. The little spark plug in the second picture is a good way to see how much room we gained.'],
  ['The wobble we could measure','Keep your eye on the cross at the centre of each wheel. The red lines tell you how far the rim strayed from one picture to the next, even while the camera moved.'],
  ['A fork in the road','Which way does your eye go first? In the early take you have to find a thin trail of oil. In the final shot a bank of poppies draws the curve for you.'],
  ['One wave, two speeds','The shape of the wave holds still. The foam at its edge keeps falling. That small movement lets us keep the car inside the curl for the whole shot.'],
  ['When the road becomes a ceiling','Start with the tyres of the red car. Keep track of the road they touch as the camera rolls over. The blue car gets a whole road of its own.'],
  ['Eighteen pictures to get home','Read the pictures from top to bottom. The body closes around the engine, but the water behind the car never reverses.'],
  ['Two things worth a closer look','Two flowers and a thread of hot metal each get their own shot. We moved a second camera close enough to see them while the rest of the scene kept playing.'],
  ['Where the oil collects','Compare the edges of the pistons. A dark mark in the right place tells you which parts rub together. Then look through the body to see where the engine sits.'],
  ['The sound of a tiny part','As a brass washer fills the screen, the engines recede. The red line marks the instant we cut to the washer. Listen for the small tick that comes with it.'],
  ['Two cars, one clock','The models began in separate files. Put both on the same stage and a difference in scale or speed would be obvious. We agreed on a ruler and a clock first.'],
  ['What made the film?','A minute of film takes 1,440 pictures. Here are the tools that shaped the cars, moved the cameras, caught the reflections and gave the metal a sound.']
];
const $=id=>document.getElementById(id);
const photo=$('print'),dialog=$('overlay'),inner=$('inner');
const num=i=>String(i+1).padStart(2,'0');
const src=i=>pages[i].image||'story/'+pages[i].key+'.jpg';
const localFiles=location.protocol==='file:'&&!pages[0].image;
if(localFiles){
  // Browsers can open a neighbouring file, but can block forced local downloads.
  $('save').removeAttribute('download');
  $('save').target='_blank';
  $('save').rel='noopener';
  $('save').innerHTML='Open JPG <span aria-hidden="true">↗</span>';
}
let current=-1;
function route(){
  const i=Math.max(0,pages.findIndex(p=>'#'+p.key===location.hash));
  if(dialog.open)dialog.close();
  if(i===current)return;
  const p=pages[i];
  current=i;
  document.title='INERTIA · '+num(i)+' / '+p.title;
  $('title').textContent=p.title;
  $('number').textContent=num(i);
  $('headline').textContent=notes[i][0];
  $('note').textContent=notes[i][1];
  photo.alt=p.alt;
  photo.src=$('save').href=src(i);
  if(!localFiles)$('save').download='Inertia-'+p.key+'.jpg';
  $('prev').disabled=i===0;
  $('next').disabled=i===pages.length-1;
  [...$('progress').children].forEach((v,k)=>v.classList.toggle('read',k<=i));
  window.scrollTo(0,0);
  if(i+1<pages.length){const upcoming=new Image();upcoming.src=src(i+1)}
}
function go(i){
  if(i<0||i>=pages.length)return;
  if(dialog.open)dialog.close();
  location.hash=pages[i].key;
}
function show(cls,title){
  $('modal-title').textContent=title;
  inner.replaceChildren();
  inner.className=cls;
  dialog.showModal();
  dialog.scrollTop=0;
}
$('contents').onclick=()=>{
  show('grid','All pages');
  pages.forEach((p,i)=>{
    const a=document.createElement('a'),img=document.createElement('img'),n=document.createElement('span');
    img.src=src(i);img.width=144;img.height=288;img.alt='';
    a.href='#'+p.key;
    a.onclick=()=>dialog.close();
    n.textContent=num(i);
    a.append(img,n,p.title);
    if(current===i)a.setAttribute('aria-current','page');
    inner.append(a);
  });
};
$('transcript').onclick=()=>{
  const p=pages[current];
  show('words',num(current)+' / '+p.title);
  const add=(t,cls='')=>{
    const el=document.createElement('p');
    el.textContent=t;el.className=cls;inner.append(el);
  };
  p.details.forEach(t=>add(t));
  add(p.alt,'caption');add(p.tool,'credit');
};
$('zoom').onclick=()=>{
  show('large',num(current)+' / '+pages[current].title);
  const copy=photo.cloneNode();
  copy.removeAttribute('id');copy.onclick=()=>dialog.close();
  inner.append(copy);inner.scrollLeft=0;
};
$('close').onclick=()=>dialog.close();
dialog.addEventListener('click',e=>{
  if(e.target!==dialog)return;
  const r=dialog.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
});
$('prev').onclick=()=>go(current-1);
$('next').onclick=()=>go(current+1);
document.addEventListener('keydown',e=>{
  if(dialog.open||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
  const keys={ArrowRight:current+1,ArrowLeft:current-1,Home:0,End:pages.length-1};
  if(Object.hasOwn(keys,e.key)){e.preventDefault();go(keys[e.key])}
});
let start=null;
$('zoom').addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
$('zoom').addEventListener('touchcancel',()=>{start=null});
$('zoom').addEventListener('touchend',e=>{
  if(!start||window.visualViewport?.scale>1)return;
  const t=e.changedTouches[0],dx=t.clientX-start.clientX,dy=t.clientY-start.clientY;
  if(Math.abs(dx)>58&&Math.abs(dx)>2*Math.abs(dy)){
    if(e.cancelable)e.preventDefault();
    go(current-Math.sign(dx));
  }
  start=null;
},{passive:false});
pages.forEach(()=>$('progress').append(document.createElement('i')));
window.addEventListener('hashchange',route);
route();
