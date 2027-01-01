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
$('music-menu').onclick=()=>{const list=$('music-list');list.hidden=!list.hidden;$('music-menu').setAttribute('aria-expanded',String(!list.hidden));if(!list.hidden){$('music-settings').hidden=true;$('music-settings-toggle').setAttribute('aria-expanded','false')}};$('music-settings-toggle').onclick=()=>{const panel=$('music-settings');panel.hidden=!panel.hidden;$('music-settings-toggle').setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden){$('music-list').hidden=true;$('music-menu').setAttribute('aria-expanded','false')}};$('music-minimize').onclick=()=>{const body=document.querySelector('#music-player .music-body');body.hidden=!body.hidden;$('music-minimize').setAttribute('aria-pressed',String(body.hidden))};$('music-maximize').onclick=()=>{const win=document.querySelector('#music-player .music-window');const big=win.classList.toggle('is-maximized');$('music-maximize').setAttribute('aria-pressed',String(big));document.querySelector('#music-player .music-body').hidden=false;$('music-minimize').setAttribute('aria-pressed','false')};$('music-close').onclick=()=>{a.pause();location.hash='home'};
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
let panX=0,panY=0,drag=null,viewMode=false,sceneVisible=false;
const zoom=1.11,clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
function limits(){return [Math.max(0,(world.clientWidth*zoom-stage.clientWidth)/2),Math.max(0,(world.clientHeight*zoom-stage.clientHeight)/2)]}
function reposition(){const [mx,my]=limits();panX=clamp(panX,-mx,mx);panY=clamp(panY,-my,my);world.style.transform='translate(-50%,-50%) translate3d('+panX.toFixed(2)+'px,'+panY.toFixed(2)+'px,0) scale('+zoom+')'}
function initPan(){const portrait=stage.clientHeight>stage.clientWidth*1.2;panX=portrait?Math.min(limits()[0],world.clientWidth*.16):0;panY=0;reposition()}
const pointerLight=$('street-lit');let lastPointer=null;function updatePointer(e){const box=world.getBoundingClientRect();if(!box.width||!box.height)return;const x=clamp((e.clientX-box.left)/box.width*100,0,100),y=clamp((e.clientY-box.top)/box.height*100,0,100);world.style.setProperty('--light-x',x.toFixed(2)+'%');world.style.setProperty('--light-y',y.toFixed(2)+'%');pointerLight.classList.add('light-active');lastPointer={clientX:e.clientX,clientY:e.clientY}}stage.addEventListener('pointermove',updatePointer);stage.addEventListener('pointerdown',updatePointer);stage.addEventListener('pointerleave',()=>{if(!drag)pointerLight.classList.remove('light-active')});stage.addEventListener('pointerup',e=>{if(e.pointerType!=='mouse')pointerLight.classList.remove('light-active')});stage.addEventListener('pointercancel',()=>pointerLight.classList.remove('light-active'));
stage.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,panX,panY};stage.setPointerCapture(e.pointerId);stage.classList.add('dragging')});
stage.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;panX=drag.panX+(e.clientX-drag.x)*1.05;panY=drag.panY+(e.clientY-drag.y)*.8;reposition();updatePointer(e)});
function stopDrag(){drag=null;stage.classList.remove('dragging')}stage.addEventListener('pointerup',stopDrag);stage.addEventListener('pointercancel',stopDrag);stage.addEventListener('lostpointercapture',stopDrag);
stage.addEventListener('keydown',e=>{const d=60;const delta={ArrowLeft:[d,0],ArrowRight:[-d,0],ArrowUp:[0,d],ArrowDown:[0,-d]}[e.key];if(delta){e.preventDefault();panX+=delta[0];panY+=delta[1];reposition()}});
window.addEventListener('resize',reposition);
function setStageMode(full){musicSection.classList.toggle('stage-mode',full);$('street-player-toggle').setAttribute('aria-pressed',String(!full));$('street-player-toggle').setAttribute('aria-label',full?'切換完整播放器':'切換滿版演出');$('street-player-toggle').title=full?'切換完整播放器':'切換滿版演出';document.querySelector('#music-player .music-body').hidden=false;viewMode=full}
$('street-player-toggle').onclick=()=>setStageMode(!viewMode);
function exitStage(){a.pause();location.hash='home'}
$('street-exit').onclick=exitStage;
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!musicSection.hidden)exitStage()});
setStageMode(true);
function whenVisible(){if(!musicSection.hidden&&!sceneVisible){sceneVisible=true;initPan()}else if(musicSection.hidden){sceneVisible=false}}window.addEventListener('hashchange',()=>requestAnimationFrame(whenVisible));requestAnimationFrame(whenVisible);
const rand=(()=>{let s=81923;return()=>((s=(s*1664525+1013904223)>>>0)/4294967296)})();
const dust=Array.from({length:92},()=>({x:rand()*1600,y:rand()*900,v:5+rand()*20,r:.5+rand()*1.65,a:.10+rand()*.34,phase:rand()*6.28,z:.35+rand()*1.05}));
const sheets=Array.from({length:10},(_,i)=>({x:120+rand()*1360,y:740+rand()*135,v:12+rand()*29,r:4+rand()*10,angle:rand()*6.28,speed:.5+rand()*1.8,phase:rand()*6.28,shade:['#b8aa90','#948779','#b0a388','#a38c73'][i%4]}));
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
function updateScene(now){requestAnimationFrame(updateScene);whenVisible();const dt=Math.min(.05,Math.max(.001,(now-last)/1000));last=now;if(musicSection.hidden)return;clock+=dt;sampleAudio(clock,dt);fc.clearRect(0,0,1600,900);
const playing=!a.paused&&!a.ended;
const bass=reduce?.025:low*.48+hit*.23,body=reduce?.015:mid*.52,treble=reduce?.01:high*.42;
// Draw color on the light sources, their immediate surfaces, and wet-pavement reflections.
fc.globalCompositeOperation='screen';
const cyan=playing?(.035+bass*.43):.018;
poly([[400,54],[579,100],[576,113],[398,69]],'168,255,214',cyan*.97);glow(480,84,105,51,'117,237,189',cyan*.5);glow(435,180,200,95,'156,231,189',cyan*.33);
poly([[378,317],[486,322],[491,337],[376,331]],'159,245,220',cyan*.86);glow(433,332,126,56,'121,231,187',cyan*.46);glow(412,391,96,100,'97,192,163',cyan*.2);
const vend=playing?(.035+body*.40+bass*.28):.018;
poly([[848,461],[922,461],[923,605],[846,613]],'109,217,249',vend*.68);glow(887,534,75,111,'78,208,240',vend*.46);glow(880,685,100,87,'81,178,214',vend*.23);reflect(873,791,19,102,'78,220,251',vend*.28,clock*1.2);
const amber=playing?(.018+body*.46+treble*.17):.015;
glow(981,450,26,36,'255,187,75',amber*.95);glow(1080,454,26,36,'255,183,65',amber*.95);glow(1043,540,143,117,'244,158,55',amber*.31);glow(1080,707,114,42,'255,178,85',amber*.36);reflect(1090,737,24,122,'237,158,60',amber*.32,clock*.9);
const red=playing?(.025+treble*.60+bass*.25):.018;
poly([[1286,361],[1375,380],[1378,433],[1282,406]],'255,91,48',red*.33);glow(1328,399,74,55,'255,75,38',red*.78);glow(1326,468,70,83,'222,66,42',red*.23);reflect(1290,700,17,114,'255,81,49',red*.36,clock*1.15);
const headlights=playing?(.025+bass*.38):.015;
poly([[1390,586],[1427,586],[1427,604],[1390,604]],'255,219,137',headlights*.87);poly([[1510,585],[1538,585],[1539,605],[1510,603]],'255,218,139',headlights*.87);glow(1409,595,42,26,'255,208,121',headlights*.67);glow(1524,595,41,25,'255,208,121',headlights*.67);reflect(1416,662,13,108,'255,205,96',headlights*.41,clock*.85);reflect(1518,666,13,112,'255,213,108',headlights*.43,clock*.8);
const window=playing?(.012+body*.20):.008;glow(931,52,125,84,'236,152,67',window*.42);glow(1327,30,43,80,'246,180,94',window*.47);glow(1449,408,48,21,'130,244,206',treble*.22);
// Moving haze is subtle and local, independent from the music.
if(!reduce){glow(1490+Math.sin(clock*.13)*80,351,280,340,'81,124,120',.013);glow(1000+Math.sin(clock*.09)*60,608,470,170,'122,145,142',.011)}
fc.globalCompositeOperation='source-over';
const parX=panX/Math.max(zoom,1)*.16,parY=panY/Math.max(zoom,1)*.12;
if(!reduce){for(const p of dust){p.x+=dt*p.v*(.7+.3*Math.sin(clock*.8+p.phase));p.y+=dt*Math.sin(clock*.66+p.phase)*5;if(p.x>1610)p.x=-10;if(p.y>900)p.y=0;if(p.y<0)p.y=900;const alpha=p.a*(.6+.3*Math.sin(clock*.9+p.phase)+.17*mid);fc.beginPath();fc.arc(p.x+parX*p.z,p.y+parY*p.z,p.r,0,Math.PI*2);fc.fillStyle='rgba(220,217,193,'+clamp(alpha,0,.48).toFixed(2)+')';fc.fill()}
for(const p of sheets){p.x+=dt*p.v*(1+.35*Math.sin(clock*.48+p.phase));p.angle+=dt*p.speed*.45;p.y+=dt*Math.sin(clock*.75+p.phase)*3;if(p.x>1650){p.x=-50;p.y=740+rand()*140}const lift=Math.max(0,Math.sin(clock*.7+p.phase))*15;paper(p.x+parX*1.4,p.y-lift+parY,p.r,p.angle,p.shade,clock*.7+p.phase)}
if(clock-gust.born>12){gust={born:clock,x:[566,687,90][Math.floor(rand()*3)],y:590+rand()*95,angle:rand()*6.28}}
const gAge=clock-gust.born;if(gAge>1&&gAge<9){const u=gAge-1;paper(gust.x+u*47+Math.sin(u*2)*15+parX,gust.y+u*22+Math.sin(u*1.4)*24+parY,13,gust.angle+u*.85,'#c2ad88',u*2)}
}
}
requestAnimationFrame(updateScene);
})();