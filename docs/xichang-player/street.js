import * as THREE from 'three';
import {loadPrograms,patchObject,materialNeedsLocal} from './material-runtime.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const $=id=>document.getElementById(id),canvas=$('scene'),status=$('status');
const qa=false,diag=null;
const audio=$('audio'),tracks=[['pulse-original.mp3',128],['pulse-rave.mp3',144]],base='../assets/';
let track=0;const toggle=()=>audio.paused?audio.play():audio.pause();
$('play').onclick=toggle;audio.addEventListener('play',()=>{$('play-icon').setAttribute('d','M5 3h5v18H5zM14 3h5v18h-5z');$('play').setAttribute('aria-label','暫停')});audio.addEventListener('pause',()=>{$('play-icon').setAttribute('d','M6 3v18l15-9z');$('play').setAttribute('aria-label','播放')});
const change=()=>{const was=!audio.paused;track=(track+1)%tracks.length;audio.src=base+tracks[track][0];if(was)audio.play()};$('prev').onclick=change;$('next').onclick=change;$('cycle').onclick=()=>{audio.loop=!audio.loop;$('cycle').setAttribute('aria-pressed',String(audio.loop))};$('seek').oninput=()=>audio.currentTime=Number($('seek').value);audio.ontimeupdate=()=>{$('seek').max=audio.duration||180;$('seek').value=audio.currentTime};
$('settings-toggle').onclick=()=>$('settings').hidden=!$('settings').hidden;$('home').onclick=()=>location.href='https://hoomie-studio.github.io/ai-skills/#music-player';
let renderer;try{renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',logarithmicDepthBuffer:true});}catch(e){status.textContent='此裝置需支援 WebGL 2 才能瀏覽完整模型';throw e}
renderer.setPixelRatio(qa?1:Math.min(devicePixelRatio,1.75));renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.85;renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.shadowMap.enabled=true;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const scene=new THREE.Scene();scene.background=new THREE.Color(0x0d1117);scene.fog=new THREE.FogExp2(0x151a24,.012);
const sky=new THREE.HemisphereLight(0x9ab6d4,0x40342d,.095);scene.add(sky);const moon=new THREE.DirectionalLight(0x9db6d2,.13);moon.position.set(10,30,18);scene.add(moon);
const camera=new THREE.PerspectiveCamera(69,1,.3,250);camera.rotation.order='YXZ';let yaw=0,pitch=0,dyaw=0,dpitch=0,initial=null;
let modelRoot=new THREE.Group();scene.add(modelRoot);const loader=new GLTFLoader();
const controls=new Set();let gyro=false,baseline=null,drag=null;
function resize(){const w=innerWidth,h=innerHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.fov=w/h<.85?82:66;camera.updateProjectionMatrix();camera.projectionMatrix.elements[9]=.22;camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()}window.addEventListener('resize',resize);resize();
canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)});canvas.addEventListener('pointermove',e=>{if(!drag)return;dyaw-=(e.clientX-drag[0])*.003;dpitch=Math.max(-.7,Math.min(.7,dpitch-(e.clientY-drag[1])*.003));drag=[e.clientX,e.clientY]});['pointerup','pointercancel','lostpointercapture'].forEach(n=>canvas.addEventListener(n,()=>drag=null));
const keys={KeyW:'forward',ArrowUp:'forward',KeyS:'back',ArrowDown:'back',KeyA:'left',ArrowLeft:'left',KeyD:'right',ArrowRight:'right'};
window.addEventListener('keydown',e=>{if(keys[e.code]){controls.add(keys[e.code]);e.preventDefault()}});window.addEventListener('keyup',e=>controls.delete(keys[e.code]));
for(const b of document.querySelectorAll('[data-move]')){b.addEventListener('pointerdown',e=>{controls.add(b.dataset.move);b.setPointerCapture(e.pointerId)});for(const n of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(n,()=>controls.delete(b.dataset.move));}
$('motion').onclick=async()=>{if(gyro){gyro=false;baseline=null;$('motion').setAttribute('aria-pressed','false');return;}if(!window.DeviceOrientationEvent){status.textContent='裝置方向感測不可用';return;}if(typeof DeviceOrientationEvent.requestPermission==='function'&&await DeviceOrientationEvent.requestPermission()!=='granted'){status.textContent='請允許方向感測';return;}gyro=true;baseline=null;$('motion').setAttribute('aria-pressed','true');};
window.addEventListener('deviceorientation',e=>{if(!gyro||e.beta==null||e.gamma==null)return;if(!baseline)baseline=[e.beta,e.gamma,dyaw,dpitch];dyaw=baseline[2]+(e.gamma-baseline[1])*.012;dpitch=Math.max(-.7,Math.min(.7,baseline[3]+(e.beta-baseline[0])*.012))});
$('reset').onclick=()=>{if(initial){camera.position.fromArray(initial.position);yaw=dyaw=initial.yaw;pitch=dpitch=initial.pitch||0;baseline=null}};
const models=new Map(),lights=[],sceneData=await fetch('manifest.json').then(r=>{if(!r.ok)throw Error('model manifest unavailable');return r.json()});initial=sceneData.camera; $('reset').click();
await loadPrograms(); let complete=0; let restored=0;const chunks=sceneData.chunks;let loading=0;const retryAfter=new Map();

// Merge only identical opaque materials that do not rely on per-object coordinates.
// Vertices, indices, per-face normals and texture UVs remain unchanged; this is a draw-call optimization, not decimation.
function batchChunk(root){
 root.updateMatrixWorld(true);const sets=new Map(),all=[];
 root.traverse(o=>{if(!o.isMesh||o.children.length||Array.isArray(o.material)||o.material.transparent||materialNeedsLocal(o.material)||o.isSkinnedMesh||o.morphTargetInfluences?.length)return;const g=o.geometry;const k=o.material.uuid+'|'+(g.index?'indexed':'nonindexed')+'|'+Object.keys(g.attributes).sort().map(key=>key+':'+g.attributes[key].itemSize+':'+g.attributes[key].array.constructor.name).join(',');if(!sets.has(k))sets.set(k,[]);sets.get(k).push(o);});
 let merged=0;const before=new Set(),oldGeoms=new Set();root.traverse(o=>{if(o.isMesh)before.add(o.geometry)});
 for(const list of sets.values()){
  if(list.length<2)continue;const copies=list.map(o=>o.geometry.clone().applyMatrix4(o.matrixWorld));let g;
  try{g=mergeGeometries(copies,false);}catch(e){console.warn('batch skipped',e);};copies.forEach(x=>x.dispose());if(!g)continue;
  const expected=list.reduce((n,o)=>n+(o.geometry.index?.count||o.geometry.attributes.position.count),0);
  if((g.index?.count||g.attributes.position.count)!==expected){g.dispose();continue;}
  let mesh=new THREE.Mesh(g,list[0].material);mesh.name='Draw batch '+list[0].material.name;mesh.castShadow=true;mesh.receiveShadow=true;root.add(mesh);
  for(const o of list){oldGeoms.add(o.geometry);o.removeFromParent();}merged+=list.length-1;
 }
 const retained=new Set();root.traverse(o=>{if(o.isMesh)retained.add(o.geometry)});for(const g of oldGeoms)if(!retained.has(g))g.dispose();
 return merged;
}
async function loadChunk(c){if(models.has(c.url)||loading>=2||((retryAfter.get(c.url)||0)>Date.now()))return;loading++;models.set(c.url,null);try{let asset;if(c.parts?.length){const parts=await Promise.all(c.parts.map(u=>fetch(u).then(r=>{if(!r.ok)throw Error('Missing model part');return r.arrayBuffer()})));const bytes=new Uint8Array(parts.reduce((n,p)=>n+p.byteLength,0));let offset=0;for(const part of parts){bytes.set(new Uint8Array(part),offset);offset+=part.byteLength;}if(bytes.byteLength!==c.bytes)throw Error('Model length mismatch');asset=await loader.parseAsync(bytes.buffer,'');}else asset=await loader.loadAsync(c.url);let reduced=diag==='native'?0:batchChunk(asset.scene); modelRoot.add(asset.scene);asset.scene.traverse(o=>{if(o.isMesh){const name=o.name+' '+(Array.isArray(o.material)?o.material.map(m=>m.name).join(' '):o.material.name);const inkSurface=/招牌|白招|直招|側招|橫招|鳥圖|鳥身|鳥羽|招字|招箱|文字|招字|字面|字形|字樣|印刷|印字|logo|ink|lettering|帆布|罩布|玻璃/i.test(name);o.receiveShadow=!inkSurface;o.castShadow=!inkSurface;if(diag==='native'||diag==='normal-off'){for(const mat of Array.isArray(o.material)?o.material:[o.material]){mat.normalMap=null;mat.bumpMap=null;mat.needsUpdate=true;}}if(diag!=='native')restored+=patchObject(o);}});models.set(c.url,asset.scene);complete++;renderer.shadowMap.needsUpdate=true;window.xichangDebug={chunks:complete,restored,meshes:renderer.info.render.calls,reduced};status.textContent='';}catch(e){models.delete(c.url);retryAfter.set(c.url,Date.now()+10000);status.textContent='附近模型載入中斷，稍後重試';console.warn(e);}finally{loading--;}}
function distance(c){const v=c.center||[0,0,0];return Math.hypot(v[0]-camera.position.x,v[2]-camera.position.z)}
// Progressive loading retains the original geometry of each chunk. No LOD or decimation.
function disposeChunk(root){modelRoot.remove(root);const geometries=new Set(),mats=new Set(),textures=new Set();root.traverse(o=>{if(o.isMesh){geometries.add(o.geometry);for(const m of (Array.isArray(o.material)?o.material:[o.material])){mats.add(m);for(const v of Object.values(m))if(v?.isTexture)textures.add(v)}}});geometries.forEach(x=>x.dispose());mats.forEach(x=>x.dispose());textures.forEach(x=>x.dispose());}
function streamNearby(){for(const c of chunks){const mesh=models.get(c.url);if(mesh&&!c.global&&distance(c)>40){disposeChunk(mesh);models.delete(c.url);}}const needed=chunks.filter(c=>c.global||distance(c)<(qa?12:22)).sort((a,b)=>Number(!!b.global)-Number(!!a.global)||distance(a)-distance(b));for(const c of needed)if(!models.has(c.url))loadChunk(c);}
streamNearby();setInterval(streamNearby,500);
const palette=[0xffc4a0,0x9bc8ff,0xff363c,0xd9d4b9];
for(let i=0;i<6;i++){const spot=new THREE.SpotLight(palette[i%4],0,10,Math.PI/3,.65,2);scene.add(spot,spot.target);spot.castShadow=i<2;spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.00005;spot.shadow.normalBias=.012;lights.push(spot);}
const signAnchors=sceneData.lights||[],disabledLights=new Set();signAnchors.forEach((a,i)=>{const l=document.createElement('label'),cb=document.createElement('input');cb.type='checkbox';cb.checked=true;cb.onchange=()=>{if(cb.checked)disabledLights.delete(i);else disabledLights.add(i)};l.append(cb,document.createTextNode(a.name.replace('MUSIC｜','')));$('fixture-list').append(l)});const beatLists=await fetch('beats.json').then(r=>r.json());let lastNearby='';let qaFrames=0;const clock=new THREE.Clock();function animate(){if(!qa||qaFrames<2||complete<3)requestAnimationFrame(animate);const dt=Math.min(.05,clock.getDelta());yaw+=(dyaw-yaw)*.15;pitch+=(dpitch-pitch)*.15;camera.rotation.set(pitch,yaw,0);let side=(controls.has('right')?1:0)-(controls.has('left')?1:0),forward=(controls.has('forward')?1:0)-(controls.has('back')?1:0);const velocity=new THREE.Vector3(side,0,-forward);if(velocity.lengthSq()){velocity.normalize().applyAxisAngle(new THREE.Vector3(0,1,0),yaw).multiplyScalar(2.8*dt);camera.position.add(velocity)}
 const near=signAnchors.map((a,i)=>({a,i,d:Math.hypot(a.position[0]-camera.position.x,a.position[2]-camera.position.z)})).sort((a,b)=>a.d-b.d).slice(0,lights.length);
 const active=near.map(x=>x.i).join(','); if(active!==lastNearby){renderer.shadowMap.needsUpdate=true;lastNearby=active;}
 const times=beatLists[track][0],t=audio.currentTime;let k=0;while(k+1<times.length&&times[k+1]<=t)k++;let block=Math.floor(k/4),start=times[block*4]||0,end=times[block*4+4]||start+1.8,phase=Math.max(0,Math.min(1,(t-start)/(end-start)));
 const show=[[.95,.04,.12,.05],[.12,.92,.02,.12],[.07,.14,1.,.07],[.52,.06,.06,.90],[.32,.75,.17,.08],[.06,.06,.82,.50],[.75,.13,.07,.12],[.025,.03,.03,.025]];
 const envelope=Math.min(1,phase*6)*Math.min(1,(1-phase)*3);
 for(let j=0;j<lights.length;j++){const light=lights[j],a=near[j]?.a;if(!a||!$('alllights').checked||disabledLights.has(near[j].i)){light.intensity=0;continue}light.position.fromArray(a.position);light.target.position.fromArray(a.target);light.color.fromArray(a.color);const strength=Number($('brightness').value),group=near[j].i%4;
 const mod=!audio.paused&&$('musiclights').checked?.03+show[block%8][group]*envelope:.27;
 light.intensity=(a.power||32)*strength*mod;}
 renderer.render(scene,camera);if(qa&&complete>=3){qaFrames++;if(qaFrames>=2){window.qaPng=canvas.toDataURL('image/png');window.xichangDebug.rendered=true;const ray=new THREE.Raycaster();window.xichangDebug.probes=[[0.0,-.9],[0.,-.74],[0.,-.55],[0.,.3]].map(v=>{ray.setFromCamera(new THREE.Vector2(...v),camera);return ray.intersectObjects(modelRoot.children,true).slice(0,3).map(h=>({name:h.object.name,material:Array.isArray(h.object.material)?h.object.material[h.face.materialIndex].name:h.object.material.name,d:h.distance.toFixed(4)}))});}}
}if(qa){window.qaManual={camera,lights,animate,controls,scene};}animate();
