import * as THREE from 'three';
const helper=`
varying vec3 xWorld,xLocal,xGenerated,xWorldNormal,xLocalNormal;
varying vec2 xUV;
float xHash(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453123);}
vec3 xGrad(vec3 p){return normalize(vec3(xHash(p),xHash(p+vec3(8.1,6.3,4.7)),xHash(p+vec3(2.8,7.2,5.9)))-.5);}
float xPerlin(vec3 p){vec3 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
float a=dot(xGrad(i),f),b=dot(xGrad(i+vec3(1,0,0)),f-vec3(1,0,0)),c=dot(xGrad(i+vec3(0,1,0)),f-vec3(0,1,0)),d=dot(xGrad(i+vec3(1,1,0)),f-vec3(1,1,0)),e=dot(xGrad(i+vec3(0,0,1)),f-vec3(0,0,1)),g=dot(xGrad(i+vec3(1,0,1)),f-vec3(1,0,1)),h=dot(xGrad(i+vec3(0,1,1)),f-vec3(0,1,1)),j=dot(xGrad(i+vec3(1,1,1)),f-vec3(1,1,1));
return clamp(.5+.5*1.5*mix(mix(mix(a,b,u.x),mix(c,d,u.x),u.y),mix(mix(e,g,u.x),mix(h,j,u.x),u.y),u.z),0.,1.);}
float xFBM(vec3 p,float detail,float rough,float lac,float distort){if(abs(distort)>.0001)p+=distort*vec3(xPerlin(p+vec3(17.,3.,7.))-.5,xPerlin(p+vec3(7.,11.,5.))-.5,xPerlin(p+vec3(4.,8.,12.))-.5);float total=0.,normalizer=0.,a=1.;for(int i=0;i<9;i++){float w=clamp(detail+1.-float(i),0.,1.);if(w<=0.)break;total+=xPerlin(p)*a*w;normalizer+=a*w;p*=max(1.,lac);a*=clamp(rough,0.,1.);}return total/max(normalizer,.0001);}
float xDivide(float a,float b){return abs(b)>.000001?a/b:0.;}
float xBrick(vec3 p,float w,float h,float s,float sm){w=max(w,.00001);h=max(h,.00001);float row=floor(p.y/h);vec2 f=fract(vec2((p.x+mod(row,2.)*w*.5)/w,p.y/h));float d=min(min(f.x,1.-f.x)*w,min(f.y,1.-f.y)*h);return 1.-smoothstep(max(s*(1.-sm),0.),max(s*(1.+sm),.000001),d);}
float xVoronoi(vec3 p,float randomness){vec3 q=floor(p),f=fract(p);float best=100.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 i=vec3(float(x),float(y),float(z));vec3 r=vec3(xHash(q+i),xHash(q+i+vec3(13.,4.,1.)),xHash(q+i+vec3(3.,7.,17.)));best=min(best,length(i+r*randomness-f));}return best;}
vec3 xRotate(vec3 p,vec3 center,vec3 axis,float angle){vec3 v=p-center;axis=normalize(axis);return center+v*cos(angle)+cross(axis,v)*sin(angle)+axis*dot(axis,v)*(1.-cos(angle));}
vec3 xEuler(vec3 v,vec3 r){v=xRotate(v,vec3(0.),vec3(1,0,0),r.x);v=xRotate(v,vec3(0.),vec3(0,1,0),r.y);return xRotate(v,vec3(0.),vec3(0,0,1),r.z);}
vec3 xRGB2HSV(vec3 c){vec4 k=vec4(0.,-1./3.,2./3.,-1.);vec4 p=mix(vec4(c.bg,k.wz),vec4(c.gb,k.xy),step(c.b,c.g));vec4 q=mix(vec4(p.xyw,c.r),vec4(c.r,p.yzx),step(p.x,c.r));float d=q.x-min(q.w,q.y);return vec3(abs(q.z+(q.w-q.y)/(6.*d+1e-10)),d/(q.x+1e-10),q.x);}
vec3 xHSV2RGB(vec3 c){vec3 p=abs(fract(c.xxx+vec3(0.,2./3.,1./3.))*6.-3.);return c.z*mix(vec3(1.),clamp(p-1.,0.,1.),c.y);}
vec3 xHSVShift(vec3 rgb,float hue,float sat,float value){vec3 x=xRGB2HSV(rgb);return xHSV2RGB(vec3(fract(x.x+hue-.5),clamp(x.y*sat,0.,1.),x.z*value));}
vec3 xColorBlend(vec3 a,vec3 b){vec3 x=xRGB2HSV(a),y=xRGB2HSV(b);return xHSV2RGB(vec3(y.xy,x.z));}

`;
const vertexHeader=`varying vec3 xWorld,xLocal,xGenerated,xWorldNormal,xLocalNormal;varying vec2 xUV;uniform vec3 xBoundMin,xBoundSpan;`;
const vertexCode=`vec3 xbp=position;xLocal=vec3(xbp.x,-xbp.z,xbp.y);xGenerated=(xLocal-xBoundMin)/max(xBoundSpan,vec3(.00001));vec4 xwp=modelMatrix*vec4(position,1.);xWorld=vec3(xwp.x,-xwp.z,xwp.y);vec3 xwn=normalize(mat3(modelMatrix)*normal);xWorldNormal=vec3(xwn.x,-xwn.z,xwn.y);xLocalNormal=vec3(normal.x,-normal.z,normal.y);xUV=uv;`;
const bumpCode=h=>`{float xH=${h};vec3 xDX=dFdx(-vViewPosition),xDY=dFdy(-vViewPosition);vec3 xR1=cross(xDY,normal),xR2=cross(normal,xDX);float xDet=dot(xDX,xR1);vec2 xD=vec2(dFdx(xH),dFdy(xH));if(abs(xDet)>.000001){vec3 nB=normalize(abs(xDet)*normal-sign(xDet)*(xD.x*xR1+xD.y*xR2));if(dot(nB,normal)>.1)normal=nB;}}`;
const texLoader=new THREE.TextureLoader(),texCache=new Map();
function loadTexture(t){
 const k=JSON.stringify(t);if(texCache.has(k))return texCache.get(k);
 const tex=texLoader.load('textures/'+t.file);tex.flipY=false;
 tex.colorSpace=t.colorspace==='sRGB'?THREE.SRGBColorSpace:THREE.NoColorSpace;
 tex.wrapS=tex.wrapT=t.extension==='REPEAT'?THREE.RepeatWrapping:t.extension==='MIRROR'?THREE.MirroredRepeatWrapping:THREE.ClampToEdgeWrapping;
 if(t.interpolation==='Closest')tex.magFilter=THREE.NearestFilter;
 texCache.set(k,tex);return tex;
}
let programs={},normalRepairs={},defaults={},repairTextures=new Map();
export async function loadPrograms(){[programs,normalRepairs,defaults]=await Promise.all(['material-programs.json','normal-repairs.json','material-defaults.json'].map(p=>fetch(p).then(r=>r.json())));
 await Promise.all([...new Set(Object.values(normalRepairs).map(x=>x.file))].map(async file=>{const t=await texLoader.loadAsync('textures/'+file);t.flipY=false;t.colorSpace=THREE.NoColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;repairTextures.set(file,t)}));
 return Object.keys(programs).length;}
const patched=new WeakSet();
function patch(mat){
 const name=mat.name,p=programs[name];if(patched.has(mat))return;
 const d=defaults[name];if(d?.base&&!mat.map&&mat.color){mat.color.setRGB(...d.base.slice(0,3));if(!mat.roughnessMap&&d.roughness!=null)mat.roughness=d.roughness;if(d.metallic!=null&&!mat.metalnessMap)mat.metalness=d.metallic;}
 const fixed=normalRepairs[name];
 if(fixed){const channel=mat.normalMap?.channel||0;const tex=repairTextures.get(fixed.file);if(tex){mat.normalMap=tex;mat.normalMap.channel=channel;mat.normalScale.set(fixed.strength,fixed.strength);mat.needsUpdate=true;}}
 if(!p)return;
 patched.add(mat);const old=mat.onBeforeCompile, uniforms={xBoundMin:{value:new THREE.Vector3()},xBoundSpan:{value:new THREE.Vector3(1,1,1)}};
 if(p.params?.length)uniforms.xP={value:new Float32Array(p.params)};
 for(const t of p.textures)uniforms[t.name]={value:loadTexture(t)};
 mat.userData.xBounds=uniforms;
 mat.onBeforeCompile=(shader,renderer)=>{
  old?.call(mat,shader,renderer);
  Object.assign(shader.uniforms,uniforms);
  shader.vertexShader=vertexHeader+'\n'+shader.vertexShader;
  shader.vertexShader=shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+vertexCode);
  shader.fragmentShader=helper+(p.params?.length?'uniform vec4 xP['+(p.params.length/4)+'];\n':'')+'\n'+p.textures.map(t=>'uniform sampler2D '+t.name+';').join('\n')+'\n'+shader.fragmentShader;
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n'+p.lines+(p.channels['Base Color']?'\ndiffuseColor.rgb=('+p.channels['Base Color']+').rgb;':'')+(p.channels.Alpha?'\ndiffuseColor.a=clamp('+p.channels.Alpha+',0.,1.);':''));
  if(p.channels.Roughness)shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp('+p.channels.Roughness+',.04,1.);');
  if(p.channels.Metallic)shader.fragmentShader=shader.fragmentShader.replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor=clamp('+p.channels.Metallic+',0.,1.);');
  if(p.channels.Bump)shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+bumpCode(p.channels.Bump));
  if(p.channels['Emission Color'])shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance=('+p.channels['Emission Color']+').rgb*'+(p.channels['Emission Strength']||mat.emissiveIntensity.toFixed(5))+';');
 };
 mat.customProgramCacheKey=()=> 'xichang-v2-'+p.shaderKey;
 mat.needsUpdate=true;
}
const min=new THREE.Vector3(),max=new THREE.Vector3(),pos=new THREE.Vector3();
export function patchObject(o){
 if(!o.isMesh)return 0;
 let n=0;for(const m of Array.isArray(o.material)?o.material:[o.material])if(programs[m.name]||normalRepairs[m.name]||defaults[m.name]){patch(m);n++;}
 if(!n)return 0;
 o.geometry.computeBoundingBox();const bb=o.geometry.boundingBox;
 // Blender Z-up coordinates corresponding to glTF Y-up local coordinates.
 const lo=new THREE.Vector3(bb.min.x,-bb.max.z,bb.min.y),hi=new THREE.Vector3(bb.max.x,-bb.min.z,bb.max.y),span=hi.clone().sub(lo);
 const prior=o.onBeforeRender;
 o.onBeforeRender=function(renderer,scene,camera,geometry,material,group){prior?.call(this,renderer,scene,camera,geometry,material,group);let u=material.userData.xBounds;if(u){u.xBoundMin.value.copy(lo);u.xBoundSpan.value.copy(span);}};
 return n;
}
export function materialNeedsLocal(mat){return !!programs[mat.name]?.coordinates?.some(x=>x==='Object'||x==='Generated'||x==='Normal');}
