/* Original same tracks and restrained light trail animation; no spectrum bars. */
(()=>{
const $=id=>document.getElementById(id),stage=$('stage'),world=$('world'),a=$('a'),play=$('play'),track=$('track'),seek=$('seek'),c=$('trails'),ctx=c.getContext('2d'),W=c.width,H=c.height,aspect=W/H;
const tracks=[['Pulse / Code — Rave','assets/pulse-rave.mp3',144],['Pulse / Code — Original','assets/pulse-original.mp3',128]];let ix=0,ac,an,freq,rms=0,pointer=[.5,.5],target=[0,0],offset=[0,0],drag=null,pan=0,hover=false,tilt=false,zero=null,lamp=0,cover=1.055;
const clip=(x,a,b)=>Math.max(a,Math.min(b,x));const ease=(a,b,k)=>a+(b-a)*k;
function size(){const w=innerWidth,h=innerHeight;let ww=Math.max(w,h*aspect),hh=ww/aspect;world.style.width=ww+'px';world.style.height=hh+'px';pan=clip(pan,-Math.max(0,(ww-w)/2),Math.max(0,(ww-w)/2));world.style.transform='translate(-50%,-50%) translateX('+pan+'px)';}
window.addEventListener('resize',size);size();
async function init(){if(!ac){const AC=window.AudioContext||window.webkitAudioContext;if(AC){ac=new AC();an=ac.createAnalyser();an.fftSize=1024;an.smoothingTimeConstant=.62;freq=new Uint8Array(an.frequencyBinCount);const s=ac.createMediaElementSource(a);s.connect(an);an.connect(ac.destination)}}if(ac&&ac.state==='suspended')await ac.resume();}
async function toggle(){try{if(a.paused||a.ended){const ready=init();if(a.ended)a.currentTime=0;await Promise.all([a.play(),ready]);$('status').textContent='';}else a.pause()}catch(e){$('status').textContent='請再按播放';}}
function switchTrack(step){let running=!a.paused;ix=(ix+step+tracks.length)%tracks.length;a.src=tracks[ix][1];track.textContent=tracks[ix][0].toUpperCase();seek.value=0;if(running)toggle();}
play.onclick=toggle;$('prev').onclick=()=>switchTrack(-1);$('next').onclick=()=>switchTrack(1);
function sync(){let state=!a.paused&&!a.ended;play.dataset.playing=String(state);play.setAttribute('aria-label',state?'暫停':'播放');play.title=state?'暫停':'播放';seek.max=Number.isFinite(a.duration)?a.duration:180;seek.value=a.currentTime||0;}
['timeupdate','loadedmetadata','play','pause','ended','seeked'].forEach(e=>a.addEventListener(e,sync));seek.oninput=()=>{if(Number.isFinite(a.duration))a.currentTime=Number(seek.value)};sync();
function aim(e){const rect=world.getBoundingClientRect();pointer=[clip((e.clientX-rect.left)/rect.width,0,1),clip((e.clientY-rect.top)/rect.height,0,1)];hover=true;}
stage.addEventListener('pointermove',e=>{aim(e);if(drag&&drag.id===e.pointerId){target=[clip(drag.x-(e.clientX-drag.px)/innerWidth*2.4,-1,1),clip(drag.y-(e.clientY-drag.py)/innerHeight*2.4,-1,1)];if(innerHeight>innerWidth*1.2){const limit=Math.max(0,(world.clientWidth-innerWidth)/2);pan=clip(drag.pan+(e.clientX-drag.px),-limit,limit);world.style.transform='translate(-50%,-50%) translateX('+pan+'px)';}}else if(e.pointerType==='mouse'){target=[clip(1-2*e.clientX/innerWidth,-1,1),clip(1-2*e.clientY/innerHeight,-1,1)]}});
stage.addEventListener('pointerdown',e=>{aim(e);drag={id:e.pointerId,px:e.clientX,py:e.clientY,x:target[0],y:target[1],pan};stage.setPointerCapture(e.pointerId);});
for(let event of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(event,()=>{drag=null;hover=false;});
stage.addEventListener('pointerleave',()=>{if(!drag){hover=false;if(!tilt)target=[0,0]}});
stage.addEventListener('keydown',e=>{const d={ArrowLeft:[.2,0],ArrowRight:[-.2,0],ArrowUp:[0,.2],ArrowDown:[0,-.2]}[e.key];if(d){e.preventDefault();target=[clip(target[0]+d[0],-1,1),clip(target[1]+d[1],-1,1)]}});
if('DeviceOrientationEvent'in window&&matchMedia('(pointer:coarse)').matches)$('gyro').hidden=false;
$('gyro').onclick=async()=>{if(tilt){tilt=false;zero=null;target=[0,0];$('gyro').setAttribute('aria-pressed','false');return}try{if(typeof DeviceOrientationEvent.requestPermission==='function'&&await DeviceOrientationEvent.requestPermission()!=='granted')throw Error();tilt=true;zero=null;$('gyro').setAttribute('aria-pressed','true')}catch{$('status').textContent='可拖曳移動視角'}};
window.addEventListener('deviceorientation',e=>{if(!tilt||!Number.isFinite(e.gamma)||!Number.isFinite(e.beta))return;if(!zero)zero=[e.gamma,e.beta];target=[clip((e.gamma-zero[0])/28,-1,1),clip((e.beta-zero[1])/28,-1,1)]},{passive:true});
const less=matchMedia('(prefers-reduced-motion:reduce)').matches;
// Light cones are anchored to actual fixture coordinates in the generated photograph.
const fixtures=[{x:444,y:316,tx:402,ty:755,dir:-1},{x:1253,y:316,tx:1293,ty:755,dir:1}];
function project(x,y,d){return[((x/W-offset[0]*(d-.4)-.5)*cover+.5)*W,((y/H-offset[1]*(d-.4)-.5)*cover+.5)*H]}
function beam(f,beat,t){
 let from=project(f.x,f.y,.49),to=project(f.tx+Math.sin(t*.65+f.dir)*17,f.ty,.60);
 let dx=to[0]-from[0],dy=to[1]-from[1],d=Math.hypot(dx,dy);
 if(d<1)return;
 const nx=-dy/d,ny=dx/d;
 const intensity=beat*(.022+.028*beat);
 const gr=ctx.createLinearGradient(...from,...to);
 gr.addColorStop(0,'rgba(153,225,247,'+(intensity*1.3)+')');gr.addColorStop(.40,'rgba(125,207,240,'+intensity+')');gr.addColorStop(1,'rgba(106,200,225,0)');
 ctx.fillStyle=gr;ctx.beginPath();ctx.moveTo(from[0]+nx*6,from[1]+ny*6);ctx.lineTo(to[0]+nx*72,to[1]+ny*72);ctx.lineTo(to[0]-nx*72,to[1]-ny*72);ctx.lineTo(from[0]-nx*6,from[1]-ny*6);ctx.closePath();ctx.fill();
 // Subtle suspended dust, visible only in the beam. No frequency bars.
 for(let j=0;j<11;j++){let u=(j*.071+t*.012)%1, l=Math.sin(j*6.71+t*.26)*u*41, px=from[0]+dx*u+nx*l,py=from[1]+dy*u+ny*l;ctx.fillStyle='rgba(177,232,247,'+(.025+beat*.035)+')';ctx.beginPath();ctx.arc(px,py,.7+j%3*.17,0,Math.PI*2);ctx.fill();}
}
// Subwoofer cones move almost imperceptibly in brightness with bass energy; not distorted geometry.
const cones=[[318,603],[412,603],[507,603],[604,603],[1138,603],[1232,603],[1324,603],[1414,603]];
function lowReflection(beat){for(const[x,y]of cones){let [px,py]=project(x,y,.68);const g=ctx.createRadialGradient(px,py,2,px,py,47);g.addColorStop(0,'rgba(125,197,218,'+beat*.018+')');g.addColorStop(1,'rgba(125,197,218,0)');ctx.fillStyle=g;ctx.fillRect(px-48,py-48,96,96);}}
function update(){let active=!a.paused&&!a.ended,low=0;if(active&&an&&freq){an.getByteFrequencyData(freq);let n=Math.max(2,Math.round(150*an.fftSize/ac.sampleRate));for(let i=1;i<=n;i++)low+=freq[i]/255;low/=n;}rms=ease(rms,active?low:0,.20);
let bpm=tracks[ix][2],t=a.currentTime||0,bounce=active?Math.exp(-8*((t*bpm/60)%1)):0,beat=clip(rms*.82+bounce*.18,0,1);
offset=[ease(offset[0],less?0:target[0]*.032,.085),ease(offset[1],less?0:target[1]*.020,.085)];lamp=ease(lamp,hover?.28:0,.1);
window.streetRenderer?.draw({offset,pointer,lamp,music:[beat,0,0],redLevel:1,cover});
ctx.clearRect(0,0,W,H);if(active&&!less){ctx.lineCap='round';for(const f of fixtures)beam(f,beat,t);lowReflection(beat);}c.dataset.beat=beat.toFixed(3);c.dataset.motion=String(active&&!less);requestAnimationFrame(update)}
requestAnimationFrame(update);
})();