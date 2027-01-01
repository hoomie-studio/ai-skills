(()=>{const $=id=>document.getElementById(id),a=$('music-audio'),canvas=$('music-visual'),c=canvas.getContext('2d');if(!a||!c)return;
const tracks=[{name:'Pulse / Code — Original',src:'assets/pulse-original.mp3',description:'MIRA · 初版音樂延長 · 128 BPM',duration:180,bpm:128,source:'assets/pulse-original.py'},{name:'Pulse / Code — Rave',src:'assets/pulse-rave.mp3',description:'MIRA · 原創電子音樂 · 144 BPM',duration:180,bpm:144,source:'assets/pulse-rave.py'}];let selected=0,shuffle=false,visual=false;let favorites=[];try{favorites=JSON.parse(localStorage.getItem('mira-music-favorites')||'[]')}catch{}
const format=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
function phase(t){if(selected===0){const cycle=t%15;return cycle>=7.5&&cycle<11.25?'鼓聲暫停':'節奏'}const bar=Math.floor(t/(4*60/144));return bar<8?'前奏':bar<24?'主段':bar<32?'累積':bar<56?'重拍段':bar<68?'節奏留白':bar<76?'再次累積':bar<100?'重拍段':'收尾'}
function sync(){const time=a.currentTime||0,dur=Number.isFinite(a.duration)?a.duration:tracks[selected].duration;$('music-seek').max=dur;$('music-seek').value=time;$('music-elapsed').textContent=format(time);$('music-duration').textContent=format(Math.round(dur));$('music-phase').textContent=phase(time)}
function status(){const playing=!a.paused&&!a.ended;$('music-center').dataset.playing=String(playing);$('music-center').setAttribute('aria-label',playing?'暫停':'播放');$('music-center').title=playing?'暫停':'播放';$('music-state').textContent=playing?'播放中':a.ended?'播放完畢':'暫停';sync()}
let audioCtx=null,gain=null,analyser=null,freqData=null;
async function prepareVolume(){if(!audioCtx){try{const AC=window.AudioContext||window.webkitAudioContext;if(AC){audioCtx=new AC();const source=audioCtx.createMediaElementSource(a);gain=audioCtx.createGain();analyser=audioCtx.createAnalyser();analyser.fftSize=2048;analyser.smoothingTimeConstant=.55;freqData=new Uint8Array(analyser.frequencyBinCount);source.connect(analyser).connect(gain).connect(audioCtx.destination);a.volume=1;gain.gain.value=Number($('music-volume').value)}}catch(e){audioCtx=null;gain=null}}if(audioCtx&&audioCtx.state==='suspended')await audioCtx.resume().catch(()=>{})}
async function toggle(){if(!a.paused&&!a.ended){a.pause();return}if(a.ended)a.currentTime=0;try{const ready=prepareVolume();const play=a.play();await Promise.all([ready,play])}catch(e){$('music-state').textContent='請再按播放'}}
function selectTrack(i,play){if(i<0||i>=tracks.length)return;if(i!==selected){selected=i;a.src=tracks[i].src;$('music-cover').src=i===0?'assets/pulse-cover.jpg':'assets/pulse-rave-cover.jpg';$('music-name').textContent=tracks[i].name;$('music-description').textContent=tracks[i].description;$('music-source').href=tracks[i].source;document.querySelectorAll('#music-tracks tr').forEach((row,j)=>row.setAttribute('aria-current',String(i===j)));refreshFavorite();sync()}if(play&&a.paused)toggle()}
$('music-prev').disabled=tracks.length<=1;$('music-next').disabled=tracks.length<=1;
$('music-prev').onclick=()=>selectTrack((selected+tracks.length-1)%tracks.length,!a.paused);$('music-next').onclick=()=>{const candidates=tracks.map((_,i)=>i).filter(i=>i!==selected);selectTrack(shuffle&&candidates.length?candidates[Math.floor(Math.random()*candidates.length)]:(selected+1)%tracks.length,!a.paused)};
for(const b of document.querySelectorAll('[data-music-track]'))b.onclick=()=>selectTrack(Number(b.dataset.musicTrack),true);
$('music-center').onclick=toggle;
$('music-seek').oninput=()=>{if(Number.isFinite(a.duration)){a.currentTime=Number($('music-seek').value);sync()}};
$('music-loop').onclick=()=>{a.loop=!a.loop;$('music-loop').setAttribute('aria-pressed',String(a.loop))};
$('music-menu').onclick=()=>{const list=$('music-list');list.hidden=!list.hidden;$('music-menu').setAttribute('aria-expanded',String(!list.hidden));if(!list.hidden){if(typeof resetMap==='function')resetMap();$('music-settings').hidden=true;$('music-settings-toggle').setAttribute('aria-expanded','false')}};$('music-settings-toggle').onclick=()=>{const panel=$('music-settings');panel.hidden=!panel.hidden;if(panel.hidden&&typeof resetMap==='function')resetMap();$('music-settings-toggle').setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden){$('music-list').hidden=true;$('music-menu').setAttribute('aria-expanded','false')}};$('music-minimize').onclick=()=>{const body=document.querySelector('#music-player .music-body');body.hidden=!body.hidden;$('music-minimize').setAttribute('aria-pressed',String(body.hidden))};$('music-maximize').onclick=()=>{const win=document.querySelector('#music-player .music-window');const big=win.classList.toggle('is-maximized');$('music-maximize').setAttribute('aria-pressed',String(big));document.querySelector('#music-player .music-body').hidden=false;$('music-minimize').setAttribute('aria-pressed','false')};$('music-close').onclick=()=>{a.pause();location.hash='home'};
$('music-shuffle').onclick=()=>{shuffle=!shuffle;$('music-shuffle').setAttribute('aria-pressed',String(shuffle))};
$('music-visual-toggle').onclick=()=>{visual=!visual;canvas.hidden=!visual;$('music-cover').hidden=visual;$('music-visual-toggle').setAttribute('aria-pressed',String(visual));$('music-visual-toggle').title=visual?'顯示封面':'顯示節拍動畫'};
function refreshFavorite(){const active=favorites.includes(tracks[selected].name);$('music-favorite').setAttribute('aria-pressed',String(active))}$('music-favorite').onclick=()=>{const name=tracks[selected].name;favorites=favorites.includes(name)?favorites.filter(x=>x!==name):[...favorites,name];try{localStorage.setItem('mira-music-favorites',JSON.stringify(favorites))}catch{}refreshFavorite()};refreshFavorite();
function volume(){const v=Number($('music-volume').value);if(gain)gain.gain.value=v;else{try{a.volume=v}catch(e){}}$('music-vol-label').value=Math.round(v*100)+'%'}$('music-volume').oninput=volume;volume();
for(const evt of ['timeupdate','loadedmetadata','seeked'])a.addEventListener(evt,sync);for(const evt of ['play','pause','ended'])a.addEventListener(evt,status);a.addEventListener('error',()=>$('music-state').textContent='音樂讀取失敗');
const W=canvas.width,H=canvas.height,TAU=2*Math.PI;function draw(){if(document.getElementById('music-player').hidden){requestAnimationFrame(draw);return}const t=a.currentTime||0,bpm=tracks[selected].bpm,beat=t*bpm/60,b=Math.floor(beat),bar=Math.floor(b/4),cycle=t%15;const drums=selected===0?!(cycle>=7.5&&cycle<11.25):bar>=2&&bar<104&&!(bar>=56&&bar<68)&&!((bar===31||bar===75)&&b%4>=2);const k=drums&&t>0?Math.exp(-9*(beat%1)):0,sub=Math.exp(-7*((beat+.5)%1));const x=W/2,y=H/2,rotation=t*.35;if(!visual){$('music-cover').style.filter='brightness('+(1+(a.paused?0:k*.075))+')';requestAnimationFrame(draw);return}
c.fillStyle='#081617';c.fillRect(0,0,W,H);c.save();c.translate(x,y);for(let i=0;i<13;i++){const r=(27+i*20)*(1+.14*k);c.beginPath();c.strokeStyle='rgba(103,215,190,'+(.09+(.08+.16*k)*(1-i/15))+')';c.lineWidth=1+i*.025;for(let s=0;s<=140;s++){const q=s/140*TAU;const r2=r*(1+.13*Math.sin(q*5+rotation+i*.19)+.04*sub*Math.cos(q*10));const xx=Math.cos(q)*r2,yy=Math.sin(q)*r2;if(s===0)c.moveTo(xx,yy);else c.lineTo(xx,yy)}c.stroke()}
for(let j=0;j<10;j++){c.beginPath();c.strokeStyle='rgba(113,205,183,'+(.2+.43*k)+')';c.lineWidth=1+3*k;for(let n=0;n<=90;n++){const r=n*4.3,angle=j*TAU/10+rotation+Math.sin(r/70-t*.55)*.45;const xx=Math.cos(angle)*r,yy=Math.sin(angle)*r;if(n===0)c.moveTo(xx,yy);else c.lineTo(xx,yy)}c.stroke()}
c.restore();c.fillStyle='rgba(0,0,0,.10)';for(let y=0;y<H;y+=4)c.fillRect(0,y,W,1);c.fillStyle='#9cddd0';c.font='14px monospace';c.fillText(bpm+' BPM  /  KICK '+k.toFixed(2),14,22);c.fillText('BAR '+String(bar+1).padStart(3,'0'),14,H-12);requestAnimationFrame(draw)}draw();sync();
const stage=$('street-stage'),world=$('street-world'),fx=$('street-fx'),fc=fx.getContext('2d'),musicSection=document.querySelector('#music-player');
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
let panX=0,panY=0,anchorX=0,anchorY=0,drag=null,viewMode=false,sceneVisible=false;
const zoom=1.0,clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
let coverFactor=1.08;let targetX=0,targetY=0,hover=false,tilt=false,gyroX=0,gyroY=0,gyroBase=null;
const depthControl=$('rave-depth-strength'),redControl=$('rave-red-strength'),gyroButton=$('street-gyro'),mapSelect=$('rave-map-select');
depthControl.oninput=()=>{$('rave-depth-number').value=(Number(depthControl.value)/1000).toFixed(3)};
redControl.oninput=()=>{$('rave-red-number').value=(Number(redControl.value)/100).toFixed(2)};
function resetMap(){mapSelect.value='scene';mapSelect.onchange();}
const mapURLs={albedo:'assets/rave-albedo.jpg',depth:'assets/rave-depth.png',normal:'assets/rave-normal.png',pillar:'assets/rave-pillar.png'};
mapSelect.onchange=()=>{const img=$('street-map-preview'),mode=mapSelect.value;img.hidden=mode==='scene';if(!img.hidden)img.src=mapURLs[mode];img.alt=mode==='scene'?'場景':mapSelect.selectedOptions[0].textContent};
function limits(){return [Math.max(0,(world.clientWidth*zoom-stage.clientWidth)/2),Math.max(0,(world.clientHeight*zoom-stage.clientHeight)/2)]}
function reposition(){const [mx,my]=limits();panX=clamp(panX,-mx,mx);panY=clamp(panY,-my,my);world.style.transform='translate(-50%,-50%) translate3d('+panX.toFixed(2)+'px,'+panY.toFixed(2)+'px,0) scale('+zoom+')'}
function initPan(){const ratio=stage.clientWidth/stage.clientHeight;coverFactor=ratio>=1.70?1.08:ratio>.85?1.035:1.06;world.style.setProperty('--rave-cover',coverFactor.toFixed(3));const portrait=stage.clientHeight>stage.clientWidth*1.2;panX=portrait?-Math.min(limits()[0],world.clientWidth*.30):0;panY=0;reposition();anchorX=panX;anchorY=panY;targetX=targetY=0}
const pointerLight=$('street-lit');let lastPointer=null;
function updatePointer(e){
  const box=world.getBoundingClientRect(),frame=stage.getBoundingClientRect();
  if(!box.width||!box.height)return;
  const x=clamp((e.clientX-box.left)/box.width*100,0,100),y=clamp((e.clientY-box.top)/box.height*100,0,100);
  world.style.setProperty('--light-x',x.toFixed(2)+'%');world.style.setProperty('--light-y',y.toFixed(2)+'%');
  pointerLight.classList.add('light-active');lastPointer={clientX:e.clientX,clientY:e.clientY};
  if(!drag&&e.pointerType==='mouse'){hover=true;targetX=clamp(1-2*(e.clientX-frame.left)/frame.width,-1,1);targetY=clamp(1-2*(e.clientY-frame.top)/frame.height,-1,1)}
}
stage.addEventListener('pointermove',updatePointer);stage.addEventListener('pointerdown',updatePointer);
stage.addEventListener('pointerleave',()=>{if(!drag){hover=false;pointerLight.classList.remove('light-active');if(!tilt)targetX=targetY=0}});
stage.addEventListener('pointerup',e=>{if(e.pointerType!=='mouse')pointerLight.classList.remove('light-active')});stage.addEventListener('pointercancel',()=>pointerLight.classList.remove('light-active'));
stage.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,panX,panY,tx:targetX,ty:targetY};hover=true;stage.setPointerCapture(e.pointerId);stage.classList.add('dragging')});
stage.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  targetX=clamp(drag.tx-dx/stage.clientWidth*3,-1,1);targetY=clamp(drag.ty-dy/stage.clientHeight*2.2,-1,1);
  // Portrait cover browsing is a separate camera framing action; depth motion is always
  // computed from the common parallax vector, not from the CSS translation.
  if(stage.clientHeight>stage.clientWidth*1.2){panX=drag.panX+dx*1.3;reposition();}
  updatePointer(e);
});
function stopDrag(){drag=null;stage.classList.remove('dragging')}
stage.addEventListener('pointerup',stopDrag);stage.addEventListener('pointercancel',stopDrag);stage.addEventListener('lostpointercapture',stopDrag);
stage.addEventListener('keydown',e=>{const delta={ArrowLeft:[.25,0],ArrowRight:[-.25,0],ArrowUp:[0,.25],ArrowDown:[0,-.25]}[e.key];if(delta){e.preventDefault();hover=true;targetX=clamp(targetX+delta[0],-1,1);targetY=clamp(targetY+delta[1],-1,1);}});
function orientation(e){
  if(!tilt||!Number.isFinite(e.gamma)||!Number.isFinite(e.beta))return;
  if(!gyroBase)gyroBase={g:e.gamma,b:e.beta};
  gyroX=clamp((e.gamma-gyroBase.g)/28,-1,1);gyroY=clamp((e.beta-gyroBase.b)/28,-1,1);
}
window.addEventListener('deviceorientation',orientation,{passive:true});
if('DeviceOrientationEvent' in window&&matchMedia('(pointer:coarse)').matches)gyroButton.hidden=false;
gyroButton.onclick=async()=>{
  if(tilt){tilt=false;gyroBase=null;gyroX=gyroY=targetX=targetY=0;gyroButton.setAttribute('aria-pressed','false');$('rave-motion-status').textContent='手機傾斜已關閉';return;}
  try{if(typeof DeviceOrientationEvent.requestPermission==='function'&&await DeviceOrientationEvent.requestPermission()!=='granted')throw Error('permission');tilt=true;gyroBase=null;gyroButton.setAttribute('aria-pressed','true');$('rave-motion-status').textContent='手機傾斜已啟用';}
  catch(e){$('rave-motion-status').textContent='未開啟感應器，可用拖曳操作';gyroButton.title='未開啟感應器，可用拖曳操作';}
};
window.addEventListener('resize',()=>{if(!musicSection.hidden)initPan()});
function setStageMode(full){musicSection.classList.toggle('stage-mode',full);$('street-player-toggle').setAttribute('aria-pressed',String(!full));$('street-player-toggle').setAttribute('aria-label',full?'切換完整播放器':'切換滿版演出');$('street-player-toggle').title=full?'切換完整播放器':'切換滿版演出';document.querySelector('#music-player .music-body').hidden=false;viewMode=full}
$('street-player-toggle').onclick=()=>setStageMode(!viewMode);
function exitStage(){a.pause();location.hash='home'}
$('street-exit').onclick=exitStage;
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!musicSection.hidden)exitStage()});
setStageMode(true);
function whenVisible(){if(!musicSection.hidden&&!sceneVisible){sceneVisible=true;initPan()}else if(musicSection.hidden){sceneVisible=false}}window.addEventListener('hashchange',()=>requestAnimationFrame(whenVisible));requestAnimationFrame(whenVisible);
const rand=(()=>{let s=81923;return()=>((s=(s*1664525+1013904223)>>>0)/4294967296)})();
const dust=Array.from({length:8},()=>({x:rand()*1600,y:rand()*900,v:5+rand()*20,r:.5+rand()*1.65,a:.05+rand()*.18,phase:rand()*6.28,z:.35+rand()*1.05}));
const sheets=Array.from({length:0},(_,i)=>({x:400+rand()*1050,y:740+rand()*135,v:12+rand()*29,r:3+rand()*5,angle:rand()*6.28,speed:.5+rand()*1.8,phase:rand()*6.28,shade:['#b8aa90','#948779','#b0a388','#a38c73'][i%4]}));
let gust={born:0,x:570,y:625,angle:0};let last=performance.now(),clock=0,low=0,mid=0,high=0,hit=0,lastPulse=0,baseLow=.15;
function avgBand(lo,hi){if(!analyser||!freqData||!audioCtx)return 0;const hz=audioCtx.sampleRate/analyser.fftSize,first=Math.max(1,Math.ceil(lo/hz)),end=Math.min(freqData.length-1,Math.floor(hi/hz));let energy=0,n=0;for(let i=first;i<=end;i++){const v=freqData[i]/255;energy+=v*v;n++}return n?Math.sqrt(energy/n):0}
function sampleAudio(t,dt){let l=0,m=0,h=0;const playing=!a.paused&&!a.ended;
if(playing&&analyser&&freqData){analyser.getByteFrequencyData(freqData);l=avgBand(30,160);m=avgBand(160,1350);h=avgBand(1350,7600)}
// The low-band onset is smoothed and rate-limited; only small localized lights react.
if(playing){baseLow+= (l-baseLow)*Math.min(dt*1.5,.1);if(l>baseLow+.055&&l>.17&&t-lastPulse>.29){hit=1;lastPulse=t}}
const ease=(prev,val)=>prev+(val-prev)*Math.min(1,dt*(val>prev?7:4));low=ease(low,l);mid=ease(mid,m);high=ease(high,h);hit*=Math.exp(-dt*4.6)}
function glow(x,y,rx,ry,color,a0){if(a0<=.002)return;fc.save();fc.translate(x,y);fc.scale(rx,ry);const g=fc.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'rgba('+color+','+a0.toFixed(3)+')');g.addColorStop(.28,'rgba('+color+','+(a0*.45).toFixed(3)+')');g.addColorStop(1,'rgba('+color+',0)');fc.fillStyle=g;fc.fillRect(-1,-1,2,2);fc.restore()}
function poly(points,color,alpha){if(alpha<=0)return;fc.beginPath();fc.moveTo(...points[0]);for(let i=1;i<points.length;i++)fc.lineTo(...points[i]);fc.closePath();fc.fillStyle='rgba('+color+','+alpha.toFixed(3)+')';fc.fill()}
function reflect(x,y,w,h,color,a0,phase){fc.save();fc.translate(x,y);fc.rotate(-.11);for(let i=0;i<15;i++){const r=i/14,v=(1-r)*a0*(.65+.35*Math.sin(phase+i*2.21)**2);glow(Math.sin(i*2.61+phase)*w*.11,i*h/15,w*(1+r*.8),Math.max(2,h/14),color,v)}fc.restore()}
function paper(x,y,w,angle,shade,phase){fc.save();fc.translate(x,y);fc.rotate(angle);fc.scale(1,.55+.38*Math.cos(phase));fc.fillStyle='rgba(0,0,0,.22)';fc.fillRect(-w*.6+2,-w*.39+2,w*1.2,w*.78);fc.fillStyle=shade;fc.beginPath();fc.moveTo(-w*.61,-w*.43);fc.lineTo(w*.55,-w*.36);fc.lineTo(w*.63,w*.37);fc.lineTo(-w*.53,w*.42);fc.closePath();fc.fill();fc.fillStyle='rgba(80,65,52,.28)';for(let i=0;i<3;i++)fc.fillRect(-w*.38,-w*.23+i*w*.18,w*.53+i*w*.07,.8);fc.restore()}
let cursorGlow=0, lastGL=0, parallaxX=0, parallaxY=0;
function updateScene(now){requestAnimationFrame(updateScene);whenVisible();const dt=Math.min(.05,Math.max(.001,(now-last)/1000));last=now;if(musicSection.hidden)return;clock+=dt;sampleAudio(clock,dt);fc.clearRect(0,0,1600,900);
const playing=!a.paused&&!a.ended;
const bass=reduce?.025:low*.48+hit*.23,body=reduce?.015:mid*.52,treble=reduce?.01:high*.42;
// Draw color on the light sources, their immediate surfaces, and wet-pavement reflections.
fc.globalCompositeOperation='screen';
// Positions follow the painted junction: fluorescent tubes on the right,
// temple lanterns and street light on the left, and their wet pavement reflections.
// Image-aligned depth and normals, instead of a single planar glow.
const pointerBox=world.getBoundingClientRect();
const cursor=lastPointer?[clamp((lastPointer.clientX-pointerBox.left)/pointerBox.width,0,1),clamp((lastPointer.clientY-pointerBox.top)/pointerBox.height,0,1)]:[.5,.5];
const active=pointerLight.classList.contains('light-active');
cursorGlow+=(Number(active)-cursorGlow)*Math.min(1,dt*9);
const strength=Number(depthControl.value)/1000*.33;
let tx=targetX,ty=targetY;
if(tilt&&!drag){tx=gyroX;ty=gyroY;}else if(!hover&&!drag&&playing&&$('rave-drift').checked){tx=Math.sin(clock*.20)*.10;ty=Math.sin(clock*.16)*.055;}
parallaxX+=(clamp(tx*strength,-.028,.028)-parallaxX)*Math.min(1,dt*6);
parallaxY+=(clamp(ty*strength*.68,-.018,.018)-parallaxY)*Math.min(1,dt*6);
const renderer=window.streetRenderer;
if(renderer?.ready && now-lastGL>31){
 lastGL=now;renderer.draw({offset:reduce?[0,0]:[parallaxX,parallaxY],pointer:cursor,lamp:cursorGlow*.75,music:playing?[bass*.9+hit*.14,body*.45,treble*.23]:[0,0,0],redLevel:Number(redControl.value)/70,cover:coverFactor});
}
if(!renderer?.ready){
 const red=playing?(.013+bass*.14):.008;
 glow(1405,185,58,76,'255,52,28',red*.65);
}
fc.globalCompositeOperation='source-over';
const parX=panX/Math.max(zoom,1)*.16,parY=panY/Math.max(zoom,1)*.12;
if(!reduce){for(const p of dust){p.x+=dt*p.v*(.7+.3*Math.sin(clock*.8+p.phase));p.y+=dt*Math.sin(clock*.66+p.phase)*5;if(p.x>1610)p.x=-10;if(p.y>900)p.y=0;if(p.y<0)p.y=900;const alpha=p.a*(.6+.3*Math.sin(clock*.9+p.phase)+.17*mid);fc.beginPath();fc.arc(p.x+parX*p.z,p.y+parY*p.z,p.r,0,Math.PI*2);fc.fillStyle='rgba(220,217,193,'+clamp(alpha,0,.48).toFixed(2)+')';fc.fill()}
for(const p of sheets){p.x+=dt*p.v*(1+.35*Math.sin(clock*.48+p.phase));p.angle+=dt*p.speed*.45;p.y+=dt*Math.sin(clock*.75+p.phase)*3;if(p.x>1650){p.x=-50;p.y=740+rand()*140}const lift=Math.max(0,Math.sin(clock*.7+p.phase))*15;paper(p.x+parX*1.4,p.y-lift+parY,p.r,p.angle,p.shade,clock*.7+p.phase)}
}
}
requestAnimationFrame(updateScene);
})();