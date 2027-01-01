/* 2.5D central projection: aligned color, inverse depth, surface normals.
   Near = white. Artwork is not a metric 3D reconstruction. */
(() => {
  const canvas=document.getElementById('street-gl'),stage=document.getElementById('street-stage');
  if(!canvas||!stage)return;
  const gl=canvas.getContext('webgl',{alpha:false,antialias:false,preserveDrawingBuffer:true});
  if(!gl){window.makeRailFallback?.(canvas,stage);return;}
  const vert='attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
  const frag=`precision highp float;
varying vec2 v;
uniform sampler2D albedo,depth,normalMap;
uniform vec2 fit, tilt, cursor;
uniform vec4 lightPower;
uniform float ambient,original,fillPower,sweep;
const float aspect=941.0/1672.0;
const float focal=1.15;
vec2 project(vec3 p){return vec2(.5+p.x*focal/(p.z*aspect),.5-p.y*focal/p.z);}
vec3 rotateRay(vec3 r){
 float a=tilt.x*.016,b=tilt.y*.014;
 r=vec3(cos(a)*r.x+sin(a)*r.z,r.y,-sin(a)*r.x+cos(a)*r.z);
 return vec3(r.x,cos(b)*r.y-sin(b)*r.z,sin(b)*r.y+cos(b)*r.z);
}
vec2 viewUV(vec2 base){
 vec3 ray=rotateRay(vec3((base.x-.5)*aspect/focal,(.5-base.y)/focal,1.));
 vec3 eye=vec3(tilt.x*.008,-tilt.y*.007,0.);
 vec2 uv=base;
 for(int i=0;i<4;i++){
   float q=texture2D(depth,clamp(uv,0.,1.)).r;
   float z=mix(3.1,1.10,q);
   vec3 point=eye+ray*(z/ray.z);
   uv=mix(uv,project(point),.78);
 }
 return clamp(uv,.001,.999);
}
vec3 posAt(vec2 uv){float z=mix(3.1,1.10,texture2D(depth,uv).r);return vec3((uv.x-.5)*aspect*z/focal,(.5-uv.y)*z/focal,z);}
float cone(vec2 uv,vec2 center,vec2 radius){vec2 p=(uv-center)/radius;return exp(-dot(p,p)*2.3);}
float illuminated(vec2 uv,vec3 n,vec2 source,float radius){
 vec3 p=posAt(uv),lp=posAt(source);lp.z-=.38;
 vec3 delta=lp-p;float dist=length(delta);
 float lambert=max(dot(n,normalize(vec3(delta.xy,-delta.z))),0.0);
 return (0.35+.65*lambert)/(1.+dist*dist/(radius*radius));
}
void main(){
 vec2 base=vec2(v.x,1.-v.y);base=(base-.5)*fit+.5;
 vec2 uv=viewUV(base);
 vec3 color=texture2D(albedo,uv).rgb;
 if(original>.5){gl_FragColor=vec4(color,1.);return;}
 vec3 n=normalize(texture2D(normalMap,uv).rgb*2.-1.);
 // Four separate sources: high aperture, left pendant, left platform, right platform.
 float a=cone(uv,vec2(.59+sweep*.13,.23),vec2(.25,.52))*illuminated(uv,n,vec2(.61,.065),1.55);
 float b=cone(uv,vec2(.145,.35),vec2(.28,.33))*illuminated(uv,n,vec2(.128,.348),.60);
 float c=cone(uv,vec2(.23+sweep*.08,.66),vec2(.31,.24))*illuminated(uv,n,vec2(.21,.65),.50);
 float d=cone(uv,vec2(.82-sweep*.09,.61),vec2(.30,.29))*illuminated(uv,n,vec2(.82,.61),.55);
 float local=lightPower.x*a+lightPower.y*b+lightPower.z*c+lightPower.w*d;
 float lamp=fillPower*cone(uv,cursor,vec2(.22,.20))*illuminated(uv,n,cursor,.55);
 // Keep scene dark at rest; only surface-local light contributions vary.
 vec3 result=color*(vec3(ambient+lamp*.78)+lightPower.x*a*vec3(.96,.98,1.)*1.4+lightPower.y*b*vec3(1.05,.48,.38)*1.4+lightPower.z*c*vec3(.55,.76,1.12)*1.4+lightPower.w*d*vec3(.95,.91,.80)*1.4);
 // Source emission is narrow and linked to its own switch, not a full-screen overlay.
 result+=vec3(.95,.35,.25)*lightPower.y*.38*cone(uv,vec2(.128,.348),vec2(.032,.016));
 result+=vec3(.50,.70,.96)*lightPower.z*.17*cone(uv,vec2(.21,.65),vec2(.018,.016));
 result+=vec3(.94,.95,1.)*lightPower.w*.15*cone(uv,vec2(.82,.61),vec2(.023,.016));
 gl_FragColor=vec4(clamp(result,0.,1.),1.);
}`;
  function shader(type,source){const sh=gl.createShader(type);gl.shaderSource(sh,source);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh;}
  let program;
  try{program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,vert));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,frag));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);}catch(e){console.warn(e);window.makeRailFallback?.(canvas,stage);return;}
  const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),gl.STATIC_DRAW);
  const p=gl.getAttribLocation(program,'p');gl.enableVertexAttribArray(p);gl.vertexAttribPointer(p,2,gl.FLOAT,false,0,0);
  const U=Object.fromEntries(['albedo','depth','normalMap','fit','tilt','cursor','lightPower','ambient','original','fillPower','sweep'].map(k=>[k,gl.getUniformLocation(program,k)]));
  function tex(unit,name,url){return new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.uniform1i(U[name],unit);resolve();};im.onerror=reject;im.src=url;});}
  let ready=false;
  Promise.all([tex(0,'albedo','assets/rail-albedo.jpg'),tex(1,'depth','assets/rail-depth.png'),tex(2,'normalMap','assets/rail-normal.png')]).then(()=>{ready=true;canvas.classList.add('ready');stage.dataset.renderer='webgl';}).catch(()=>window.makeRailFallback?.(canvas,stage));
  window.railRenderer={draw({tilt,lights,original,ambient,cursor,fill,sweep=0}){
    if(!ready)return false;const r=canvas.getBoundingClientRect();if(!r.width||!r.height)return false;
    const ratio=Math.min(window.devicePixelRatio||1,2,1600/Math.max(r.width,r.height));
    const w=Math.max(1,Math.round(r.width*ratio)),h=Math.max(1,Math.round(r.height*ratio));
    if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h);}
    const ar=w/h,src=941/1672,scale=1.08;
    const fx=Math.min(1,ar/src)/scale,fy=Math.min(1,src/ar)/scale;
    gl.uniform2f(U.fit,fx,fy);gl.uniform2fv(U.tilt,tilt);gl.uniform4fv(U.lightPower,lights);gl.uniform1f(U.ambient,ambient);gl.uniform1f(U.sweep,sweep);gl.uniform1f(U.original,original?1:0);
    gl.uniform2f(U.cursor,(cursor[0]-.5)*fx+.5,(cursor[1]-.5)*fy+.5);gl.uniform1f(U.fillPower,fill);
    gl.drawArrays(gl.TRIANGLES,0,6);
    stage.dataset.camera=tilt.map(x=>x.toFixed(3)).join(',');stage.dataset.lights=lights.map(x=>x.toFixed(3)).join(',');stage.dataset.projection='central-perspective-depth';
    return true;
  }};
})();
