'use strict';
// All sizes are in 720 × 1440 design units. The pictures are real exposures.
// The artboards, diagrams and type remain editable independently of the renders.
const $=s=>document.querySelector(s);
const total=14, pad=v=>String(v).padStart(2,'0');
let page=null, order=0;
function layer(tag,cls,css,html=''){
 const e=document.createElement(tag);
 e.className=cls;e.style.cssText=css;e.innerHTML=html;
 page.append(e);return e;
}
function spread(key,theme,chapter,tool,description){
 order++;
 page=document.createElement('section');
 page.id=pad(order)+'-'+key;page.className=theme;
 page.dataset.description=description;page.dataset.chapter=chapter;page.dataset.tool=tool;
 page.setAttribute('aria-label',description);
 $('#book').append(page);
 layer('header','','','<div class="brand"><span class="mark"></span><b>INERTIA</b></div><div class="index">'+chapter+' <i>/</i> '+pad(order)+' '+'<span style="opacity:.65">of '+total+'</span></div>');
 const rail=Array.from({length:total},(_,i)=>'<i class="'+(i<order?'on':'')+'"></i>').join('');
 layer('footer','','','<div class="tool">'+tool+'</div><div class="rail" aria-hidden="true">'+rail+'</div>');
}
function box(x,y,w,h){return 'left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+h+'px;'}
function txt(y,sz,words,cls='copy',x=38,w=644,color='',css=''){
 return layer('div','text '+cls,'left:'+x+'px;top:'+y+'px;width:'+w+'px;font-size:'+sz+'px;color:'+color+';'+css,words.split('|').map(s=>'<span>'+s+'</span>').join(''));
}
const warm='var(--accent)',dim='var(--muted)',paper='var(--ivory)',red='#ff654a',sky='#93cfff';
function tag(y,t,x=38,w=644,c=warm){return txt(y,19,t,'label',x,w,c)}
function rule(y,x=38,w=644){layer('div','line',box(x,y,w,1))}
function caption(y,t,x=38,w=644,c=''){return txt(y,24,t,'caption',x,w,c)}
function image(key,x,y,w,h,z=1,fx=50,fy=50){
 const src=key.startsWith('../')?key:'plates/'+key+'.jpg';
 const crop='transform:scale('+z+');transform-origin:'+fx+'% '+fy+'%;object-position:'+fx+'% '+fy+'%';
 const e=layer('figure','picture',box(x,y,w,h),'<img alt="" src="'+src+'" style="'+crop+'">');
 e.dataset.plate=key;return e;
}
function full(key,y,h,z=1,fx=50,fy=50){return image(key,0,y,720,h,z,fx,fy)}
function badge(x,y,t,style=''){return layer('div','idtag','left:'+x+'px;top:'+y+'px;'+style,t)}
function vector(x,y,w,h,data){
 return layer('div','vector',box(x,y,w,h),'<svg role="presentation" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" xmlns="http://www.w3.org/2000/svg">'+data+'</svg>');
}
function path(d,stroke,w=2,options=''){return '<path d="'+d+'" stroke="'+stroke+'" fill="none" stroke-linejoin="round" stroke-width="'+w+'" '+options+'/>'}
function circle(x,y,r,c,fill='none',w=2){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="'+c+'" stroke-width="'+w+'" fill="'+fill+'"/>'}
function labelOnBlack(x,y,t){badge(x,y,t,'background:#0d0f10;color:#fff7ea')}
function spindle(cx,cy,r,count){
 let teeth='',col='currentColor';
 for(let i=0;i<24;i++){
  const a=Math.PI*i/12,dr=i%6===0?9:4;
  teeth+=path('M'+(cx+Math.cos(a)*(r-dr))+' '+(cy+Math.sin(a)*(r-dr))+'L'+(cx+Math.cos(a)*r)+' '+(cy+Math.sin(a)*r),col,i%6===0?2:1);
 }
 return teeth+path('M'+(cx+3)+' '+(cy-r-6)+'A'+(r+6)+' '+(r+6)+' 0 1 1 '+(cx-15)+' '+(cy-r-3),warm,3)+
 '<path fill="var(--accent)" d="M'+(cx-22)+' '+(cy-r-9)+'l15 4-10 11z"/>'+
 '<text x="'+cx+'" y="'+(cy+11)+'" fill="currentColor" font-weight="800" text-anchor="middle" font-size="32">'+count+'</text>';
}

// 01 / The premise
spread('inertia','night','The film','Making a one-minute film with code',
 'A red Mercedes opens up in front of a breaking wave. On a road lined with poppies, a blue Bugatti is already pulling away from its own engine.');
txt(105,153,'INERTIA','display',32,647,paper,'transform:skewX(-11deg);');
txt(268,35,'Two vintage cars come apart at speed.|How do you make that feel real?','lead');
full('Inertia-Tide',391,411,1.02,59,50);
full('Inertia-Bloom',809,361,1,48,52);
labelOnBlack(0,391,'17 &nbsp; / &nbsp; The Braking Distance');
labelOnBlack(0,809,'08 &nbsp; / &nbsp; Tangent');
txt(1210,30,'We built both cars in 3D, right down to|the screws. Then we chose which rules|of motion to break.','copy');

// 02 / The body
spread('body','', 'Building the body','Python &nbsp; / &nbsp; Blender',
 'Three views of the Mercedes show the ribs of the body, the silver skin sweeping over them and the finished car.');
txt(104,78,'A car made of|<em>25 slices.</em>','h');
txt(285,29,'We drew 25 outlines across the Mercedes,|from nose to tail. A Python script joined the|curves into one smooth body in Blender.');
full('shell55',424,280,1.02);
full('shell74',709,280,1.01);
full('shell100',994,280,1.01);
for(const [y,s] of [[424,'01   The curves'],[709,'02   Fitting the skin'],[994,'03   The silver body']])badge(0,y,s);
caption(1309,'The wheel arches and cockpit share those curves.');

// 03 / The mechanism
spread('engine','night','Setting the rhythm','Blender &nbsp; / &nbsp; Python',
 'The Bugatti’s camshaft sits above the valves. Eight exposed pistons and the crankshaft line up underneath. The cutaway makes the timing visible.');
page.style.setProperty('--accent',sky);
txt(101,73,'Eight pistons.|<em>One rhythm.</em>','h');
full('cam128',274,408,1.06);
txt(706,29,'The pistons move up and down as the lower|shaft turns. The upper shaft opens the valves|to let gases in and out.','copy');
rule(836);
vector(44,882,629,105,spindle(50,50,43,'2')+spindle(388,50,43,'1')+path('M270 50h36m-9 -8 9 8-9 8','var(--rule)',3));
tag(896,'Turns',162,139,sky);caption(929,'Crankshaft',162,146);
tag(896,'Turn',503,149,sky);caption(929,'Camshaft',503,157);
rule(1018);
full('cam18',1051,201,1,50,46);
txt(1277,26,'We linked the two shafts in code. That kept all 24|valves in time, even as the engine came apart.','copy');

// 04 / A shot changes the build
spread('bonnet','racing','Finding the shot','Blender &nbsp; / &nbsp; Camera tests',
 'In the early view, blue bodywork fills the left side. In a later take the panel lifts higher and a loose spark plug appears above the pistons.');
txt(104,76,'The bonnet|<em>blocked the shot.</em>','h');
txt(284,30,'We wanted to fly the camera through the|engine. The first time, we filmed a sheet|of blue metal instead.');
image('../tangent/flight/0319.png',38,428,644,272);
tag(724,'Take 12',38,129);caption(720,'The panel hides most of the pistons.',178,502);
image('../tangent/free/0308.png',38,795,644,272);
tag(1091,'Take 16',38,129);caption(1087,'A higher lift opens up the view.',178,502);
rule(1153);
txt(1191,30,'Changing how the bonnet moved gave the|camera room to pass. Look for the spark|plug floating above the pistons.','lead');

// 05 / A real measurement
spread('wheel','','Fixing the wheel','Python &nbsp; / &nbsp; OpenCV',
 'Two pictures of the front wheel at frame 26 show the original wobble and the corrected wheel. Underneath, equal-scale graphs trace the remaining movement between pictures.');
txt(106,74,'Why did the wheel|<em>keep shaking?</em>','h');
txt(284,29,'Between frames, the wheel swung off its|axle. We centred the tyre and rim on the|hub and slowed the opening shot.');
const wobble=(data)=>{
 const pts=data.map((v,i)=>(i===0?'M':'L')+(i*304/(data.length-1)).toFixed(2)+' '+(100-4.35*v).toFixed(2)).join('');
 return path('M0 100H304M0 50H304M0 0H304','var(--rule)',1)+path(pts,'var(--accent)',3.3);
};
for(const [x,k,title,v,r] of [[38,'old16','Before','14.03',readings.early],[369,'new26','After','0.19',readings.final]]){
 tag(446,title,x,310);
 const pic=image(k,x,486,313,329);
 pic.firstChild.className='loc';
 pic.firstChild.style.cssText='width:1105px;height:auto;left:-421.7px;top:-33.4px';
 vector(x+156.5-30,486+164.5-30,60,60,circle(30,30,3,'#fff','#fff',1)+path('M0 30h19m22 0h19M30 0v19m0 22v19','#fff',2));
 vector(x+4,862,304,111,wobble(r));
 txt(1002,73,v,'num',x,245);
 txt(1035,24,'px','caption',x+(title==='Before'?202:158),64,dim);
}
tag(1099,'Typical jump in pixels, frame to frame',38,644,'var(--fg)');
rule(1155);
txt(1192,29,'We tracked the front rim over 60 frames and|took out the camera’s movement. The jump|fell to less than a fifth of a pixel.');

// 06 / A change of direction
spread('fork','','Two paths','Blender &nbsp; / &nbsp; Motion and scenery',
 'The early scene shows the tyre tracks turning as the oil goes straight. In the main film, the chassis takes the straight branch and the loose engine follows the flowers around the bend.');
page.style.setProperty('--accent','#075ca0');
txt(102,75,'We gave the engine|<em>its own road.</em>','h');
full('Tangent-0544',287,319);
tag(638,'First idea');
txt(677,28,'The Bugatti turned. Its engine carried on|straight. Two tyre marks and a thin line of oil|had to explain the split.');
full('Inertia-Bloom',811,340);
tag(1185,'Final film');
txt(1222,28,'We reversed the idea. Now the car goes straight|and the engine follows the flowers. Both paths|meet again while the car is still moving.');

// 07 / Water
spread('wave','azure','The sandbar','Blender &nbsp; / &nbsp; Water and spray',
 'A monochrome study reveals the lip of a wave. Two versions of the sliding Mercedes show the change from a heavy splash to a finer sheet. Vermilion bodywork hangs in front of the final wave.');
txt(105,77,'The wave waits.|<em>The water moves.</em>','h');
full('brakewave85',291,284);
badge(0,291,'Water study');
txt(614,29,'We held the wave just before it broke. Foam|fell from the lip, but the curl stayed open|long enough to frame the flying bonnet.');
image('../braking/tide/proofs/kick107.png',38,763,316,185,2.36,15,72);
image('../braking/tide/proofs/lace107.png',366,763,316,185,2.36,15,72);
tag(970,'Heavy splash',38,310);tag(970,'Finer spray',366,310);
full('Inertia-Tide',1027,300,1,52,50);

// 08 / Camera geometry
spread('crossing','night','The crossing','Blender &nbsp; / &nbsp; Camera movement',
 'A red car seems to sit on the ground. During a half roll the road turns into a ceiling. A blue car appears beneath it on a second road in the same scene.');
txt(106,80,'Which way is up?','h');
txt(223,29,'Start close to the red car. Pull back as the|camera rolls half a turn. What looked like|the ground is now the ceiling.');
full('main902',359,227,1.09,50,52);
full('main968',592,246,1.06,51,48);
full('Inertia-Crossing',844,313);
for(const [y,s] of [[359,'01'],[592,'02'],[844,'03']])badge(0,y,s,'background:var(--accent);color:#111');
txt(1203,82,'4.88','num',34,237,warm);
txt(1276,25,'metres apart','caption',38,238);
txt(1192,28,'Both roads share one 3D scene.|We could follow either car and|still see the other one pass|overhead.','copy',282,400);

// 09 / Timed return
spread('return','', 'The return','Python &nbsp; / &nbsp; Timing the motion',
 'Three exposures show the red car with its engine in the air, its wings closing around the wheels and its body restored. Water continues to trail from the tyres.');
txt(99,76,'Back together in|<em>¾ of a second.</em>','h');
txt(283,28,'We gave the engine a head start. Once it|was home, the panels could close around it.|The fasteners came in last.');
for(const [y,f,t] of [[418,829,'01'],[649,838,'10'],[880,846,'18']]){
 full('main'+f,y,225,1.04,52,52);
 badge(0,y,'Frame '+t);
}
txt(1145,84,'26','num',35,139,warm);
txt(1185,33,'mm','heavy',148,114);
txt(1253,19,'Smallest step','label',39,219,dim);
txt(1141,29,'Even at its slowest, the car|moved forward by 26 mm|between pictures. Watch the|spray follow the rear wheel.','copy',275,406);

// 10 / Detail cameras
spread('close','terracotta','Small details','Blender &nbsp; / &nbsp; Two cameras',
 'A marigold and a poppy catch on a radiator thermometer. A hot filament is visible behind the glass of the Mercedes headlamp. These close views share their clocks with the wider scenes.');
txt(105,75,'Four seconds|<em>up close.</em>','h');
full('Inertia-Poppy',294,385,1.13,51,48);
tag(714,'08   /   The thermometer');
txt(753,28,'We planted 25,703 clumps of flowers in the|scene. Look for the two blooms that hitch|a ride on the Bugatti’s thermometer.');
full('Inertia-Filament',895,299,1.04,52,54);
tag(1228,'17   /   The headlamp');
txt(1267,27,'The second camera leaves a piston to follow a|bulb that still glows behind the fluted glass.');

// 11 / Light
spread('metal','night','Surface and light','Cycles &nbsp; / &nbsp; Light and materials',
 'Two early renders show the change from clean aluminium to stained piston rings. The blue Bugatti shares its silhouette with a see-through study of the same model.');
page.style.setProperty('--accent',sky);
txt(107,72,'What makes metal|<em>look used?</em>','h');
image('../tangent/machine/0004.png',0,298,356,321,1.18,36,53);
image('../tangent/wet/0004.png',364,298,356,321,1.18,36,53);
tag(649,'Clean aluminium',38,298);
tag(649,'Oil at the rings',388,296);
txt(705,28,'We added dark rings and streaks to the pistons.|Cycles, the light simulator in Blender, follows|the light as it bounces between the parts.');
const wipe=full('Tangent-0091',865,329);
const inside=full('Tangent-0091-inside',865,329);
inside.style.clipPath='polygon(0 0,58% 0,43% 100%,0 100%)';
vector(0,865,720,329,path('M417 0 310 329',sky,3));
tag(1227,'Inside the same model');
txt(1267,28,'For the X-ray effect we let hidden parts show|through. More layers make a brighter mark.');

// 12 / Sound
spread('sound','','Sound design','Sound &nbsp; / &nbsp; Python',
 'A brass washer engraved with 17 fills the screen. The graph shows the level of the final stereo mix on either side of the cut to the washer.');
txt(102,76,'A coin gave the|<em>washer its voice.</em>','h');
full('main1148',302,347,1.18,51,52);
txt(685,29,'At 47½ seconds we cut from two engines to|one brass washer. A slowed coin sound and|a tiny metallic tick bring it close to your ear.');
rule(833);
tag(870,'Two seconds of the final mix');
const spikes=readings.mix.map((a,i)=>'M'+(i*643/239).toFixed(1)+' '+(81-a*76).toFixed(1)+'v'+(a*152).toFixed(1)).join('');
vector(38,935,644,162,path('M0 81H644','var(--rule)',1)+path(spikes,'var(--ink)',1.76)+path('M322 -9V171',warm,3)+circle(322,81,6,warm,warm));
tag(1125,'46.5 s',38,111,dim);tag(1125,'47.5 s',325,120);tag(1125,'48.5 s',607,97,dim);
rule(1182);
txt(1220,28,'Sound supplied the music and effects. Python|placed the little impacts against the pictures|and moved the engines between your ears.');

// 13 / Sharing a stage
spread('team','racing','The crew','Codex &nbsp; / &nbsp; Parallel production',
 'The Bugatti and the Mercedes were built separately, at the same scale. They come together on a single black stage before their outdoor scenes.');
txt(103,74,'Two cars built|<em>in parallel.</em>','h');
txt(285,29,'We gave two Codex agents a car each. One|worked on the Bugatti and its flower road.|The other built the Mercedes and the surf.');
image('main26',0,425,357,334,1.42,46,46);
image('main95',363,425,357,334,1.42,49,53);
tag(784,'08   /   Bugatti',38,287);tag(784,'17   /   Mercedes',386,297);
txt(866,28,'We agreed on metres and 24 pictures a second.|That let us bring both cars into one Blender|scene and move a single camera between them.');
full('Inertia-Grid',1025,307,1.03,51,50);

// 14 / The stack
spread('tools','night','The tools','INERTIA &nbsp; / &nbsp; Production notebook',
 'The blue and silver cars share a stage. Six short entries explain how the code, models, lighting, sound, edit and interactive player fit together.');
txt(103,78,'One minute.|<em>1,440 pictures.</em>','h');
full('Inertia-Release',285,280);
const steps=[
 ['Codex + Python','Two coding agents each built a car.|Python set the parts in motion.'],
 ['Blender','We staged the cars, roads and cameras|in a shared three-dimensional world.'],
 ['Cycles','It traced light and reflections to turn|each moment into a picture.'],
 ['Sound + Python','We layered music, engine sounds and|small metal clicks against the action.'],
 ['OpenCV + FFmpeg','We adjusted the colour and joined the|pictures and sound into a film.'],
 ['HTML + JavaScript','The browser lets you stop the film,|switch views and explore the parts.']
];
for(let i=0;i<steps.length;i++){
 const y=605+119*i;
 if(i)rule(y-11);
 txt(y+9,24,steps[i][0],'heavy',38,205,warm);
 txt(y+5,24,steps[i][1],'copy',267,415,paper,'line-height:1.22');
}

// Fit one line at a time without reflowing the vertical rhythm.
window.composed=(async()=>{
 await Promise.all([document.fonts.ready,...[...document.images].map(pic=>pic.decode())]);
 await document.fonts.ready;
 for(const el of document.querySelectorAll('.text')){
  const lines=[...el.children];
  const s=Math.min(1,el.clientWidth/Math.max(...lines.map(a=>a.offsetWidth)));
  for(const line of lines)line.style.transform='scaleX('+s+')';
  el.dataset.squeeze=s.toFixed(3);
 }
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 return true;
})();
