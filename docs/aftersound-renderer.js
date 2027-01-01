// Rave room: aligned texture rendering, with a genuinely separate foreground layer.
(() => {
  const initial=document.getElementById('street-gl');if(!initial)return;
  const root='assets/';
  const urls=['aftersound-bg-albedo.jpg','aftersound-bg-depth.png','aftersound-bg-normal.png','aftersound-material.png','aftersound-pillar.png','aftersound-normal.png'].map(p=>root+p);
  const names=['uAlbedo','uDepth','uNormal','uMaterial','uPillar','uPillarNormal'];
  const image=url=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=reject;im.src=url;});
  const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
  // coords in normalized source-image space: the real red caged lamp in the photograph.
  const LIGHT=[856/1672,309/941];
  function data(canvas,delta,light,pulse){
    canvas.dataset.offset=delta.map(x=>x.toFixed(4)).join(',');
    canvas.dataset.foregroundOffset=delta.map(x=>(x*2.2).toFixed(4)).join(',');
    canvas.dataset.light=light.toFixed(3);
    canvas.dataset.red=pulse.toFixed(3);
  }
  function fallback(old){
    const cv=old.cloneNode(false);old.replaceWith(cv);const ctx=cv.getContext('2d',{alpha:false});if(!ctx)return;
    let ready=false,W,H,aspect,albedo,dep,normal,material,pillar,pillarNormal,out,edgeWeights,last=0,lastKey='';
    function map(im){const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const c=tmp.getContext('2d',{willReadFrequently:true});c.drawImage(im,0,0,W,H);return c.getImageData(0,0,W,H).data;}
    const at=(u,v)=>((clamp(Math.round(v*(H-1)),0,H-1)*W)+clamp(Math.round(u*(W-1)),0,W-1))*4;
    const depthAt=(u,v)=>dep[at(u,v)]/255;
    window.streetRenderer={
      get ready(){return ready},
      draw({offset,pointer,lamp,music,redLevel=1,cover=1.08}){
        if(!ready)return false;const t=performance.now();if(t-last<85)return true;
        const beat=clamp(music[0]+music[1]*.22,0,1),red=redLevel*(1+beat*.20);
        data(cv,offset,lamp,red);
        const neutral=Math.abs(offset[0])+Math.abs(offset[1])<.0002&&lamp<.008&&beat<.012&&Math.abs(redLevel-1)<.01;
        if(neutral){cv.classList.remove('ready');lastKey='';return true;}
        const key=[...offset,...pointer,lamp,red,cover].map((x,i)=>x.toFixed(i<2?4:2)).join(',');if(key===lastKey)return true;lastKey=key;last=t;
        const px=(pointer[0]-.5)/cover+.5,py=(pointer[1]-.5)/cover+.5;
        const lightDepth=Math.min(1.25,depthAt(px,py)+.32),b=out.data;
        const color=new Float32Array(3),fc=new Float32Array(3);
          const shade=(pixels,nm,idx,su,sv,z,fg,result)=>{
            const nx=nm[idx]/127.5-1,ny=nm[idx+1]/127.5-1,nz=nm[idx+2]/127.5-1;
            let r=pixels[idx],g=pixels[idx+1],bl=pixels[idx+2];
            if(!fg){
              const lx=(LIGHT[0]-su)*aspect,ly=LIGHT[1]-sv,lz=.31,d2=lx*lx+ly*ly+lz*lz,inv=1/Math.sqrt(d2);
              const diffuse=Math.max(0,(nx*lx+ny*ly+nz*lz)*inv);
              const actual=material[idx+1]/255;
              const lit=red*actual*(.34+diffuse*.46)*Math.exp(-7*d2)/(1+4*d2);
              const core=material[idx]/255;
              r=r*(1+lit*.25)+lit*12+core*beat*red*32+actual*beat*red*15;g=g*(1+lit*.045)+lit*2+core*beat*red*7;bl=bl*(1+lit*.025);const bmask=material[idx+2]/255;const bdx=((su<.5?.2656:.7494)-su)*aspect,bdy=.336-sv,bdz=.38,bd2=bdx*bdx+bdy*bdy+bdz*bdz;const bdiff=Math.max(0,(nx*bdx+ny*bdy+nz*bdz)/Math.sqrt(bd2));const cold=bmask*beat*(.16+.16*bdiff);r+=cold*9;g+=cold*52;bl+=cold*62;
            }
            if(lamp>.01){
              const dx=(px-su)*aspect,dy=py-sv,dz=(lightDepth-z)*.52+.11,d2=dx*dx+dy*dy+dz*dz;
              if(d2<.40){const inv=1/Math.sqrt(d2+.000001),ndl=Math.max(0,(nx*dx+ny*dy+nz*dz)*inv);
                let occ=0;if(!fg){for(let k=1;k<=4;k++){const a=k/5;occ=Math.max(occ,clamp((depthAt(lerp(su,px,a),lerp(sv,py,a))-lerp(z,lightDepth,a)-.028)/.09,0,1));}}
                const intensity=lamp*ndl*Math.exp(-7*d2)/(1+18*d2)*(1-occ*.76)*.66;
                r*=1+intensity;g*=1+intensity*.96;bl*=1+intensity*.87;
              }
            }
            result[0]=r;result[1]=g;result[2]=bl;
          };
        for(let iy=0;iy<H;iy++)for(let ix=0;ix<W;ix++){
          const u=(ix/(W-1)-.5)/cover+.5,v=(iy/(H-1)-.5)/cover+.5,dst=(iy*W+ix)*4;
          const ew=edgeWeights[at(u,v)/4];let pu=u,pv=v;
          for(let k=0;k<5;k++){const z=depthAt(pu,pv)-.4;pu=lerp(pu,u+offset[0]*ew*z,.5);pv=lerp(pv,v+offset[1]*ew*z,.5);}
          // Independent foreground UV: it is never warped using background depth.
          const fu=u+offset[0]*2.2,fv=v+offset[1]*2.2,fi=at(fu,fv),alpha=pillar[fi+3]/255;
          const bi=at(pu,pv);shade(albedo,normal,bi,pu,pv,dep[bi]/255,false,color);
          if(alpha>.001){
            shade(pillar,pillarNormal,fi,fu,fv,.995,true,fc);
            for(let k=0;k<3;k++)b[dst+k]=lerp(color[k],fc[k],alpha);
          }else{b[dst]=color[0];b[dst+1]=color[1];b[dst+2]=color[2];}
          b[dst+3]=255;
        }
        ctx.putImageData(out,0,0);cv.classList.add('ready');return true;
      }
    };
    Promise.all(urls.map(image)).then(ims=>{
      aspect=ims[0].width/ims[0].height;W=matchMedia('(max-width:700px)').matches?720:1200;H=Math.round(W/aspect);cv.width=W;cv.height=H;
      [albedo,dep,normal,material,pillar,pillarNormal]=ims.map(map);out=ctx.createImageData(W,H);edgeWeights=new Float32Array(W*H);
      for(let y=0;y<H;y++)for(let x=0;x<W;x++){const z=dep[(y*W+x)*4]/255;let e=0;
        for(const [dx,dy] of [[4,0],[-4,0],[0,4],[0,-4]])e=Math.max(e,Math.abs(dep[(clamp(y+dy,0,H-1)*W+clamp(x+dx,0,W-1))*4]/255-z));
        const k=clamp((e-.028)/.13,0,1);edgeWeights[y*W+x]=1-.80*k*k*(3-2*k);}
      ready=true;cv.dataset.ready='true';cv.dataset.renderer='canvas2d';cv.parentElement.classList.add('webgl-ready');data(cv,[0,0],0,1);
    }).catch(e=>{cv.dataset.ready='false';console.warn('Rave texture load',e);});
  }
  let gl;try{gl=initial.getContext('webgl',{alpha:false,antialias:false,powerPreference:'high-performance'});}catch(e){}
  if(!gl){fallback(initial);return;}
  const vs=`attribute vec2 pos;varying vec2 vUV;void main(){vUV=vec2(pos.x*.5+.5,.5-pos.y*.5);gl_Position=vec4(pos,0.,1.);}`;
  const fs=`precision highp float;
  varying vec2 vUV;
  uniform sampler2D uAlbedo,uDepth,uNormal,uMaterial,uPillar,uPillarNormal;
  uniform vec2 uOffset,uPointer;
  uniform float uLamp,uAspect,uRed,uBeat,uCover;
  float d(vec2 p){return texture2D(uDepth,clamp(p,0.,1.)).r;}
  vec3 lin(vec3 c){return pow(max(c,vec3(0.)),vec3(2.2));}
  vec3 srgb(vec3 c){return pow(clamp(c,0.,1.),vec3(1./2.2));}
  vec3 shade(vec3 color,vec3 n,vec2 p,float z,vec4 material,float fg){
    vec3 c=lin(color);
    // Actual point source, locally restricted by a painted light-contribution mask.
    if(fg<.5){
      vec2 light=vec2(.5120,.3284);
      vec3 lv=vec3((light.x-p.x)*uAspect,light.y-p.y,.31);
      float ds=dot(lv,lv);
      float diff=max(dot(n,normalize(lv)),0.);
      float pulse=uRed*(1.+.20*uBeat);
      float a=material.g*pulse*(.34+.46*diff)*exp(-7.*ds)/(1.+4.*ds);
      c*=1.+a*vec3(1.40,.14,.07);
      c+=a*vec3(.021,.0018,.0007);
      float dyn=material.g*uRed*uBeat*.16*(.55+.45*diff);
      c.r+=dyn*.22+material.r*uBeat*uRed*.11;
      c.g+=material.r*uBeat*uRed*.025;vec2 blueLamp=vec2(p.x<.5?.2656:.7494,.336);vec3 bv=vec3((blueLamp.x-p.x)*uAspect,blueLamp.y-p.y,.38);float bd=max(dot(n,normalize(bv)),0.);float cold=material.b*uBeat*(.09+.12*bd);c+=cold*vec3(.018,.12,.17);
    }
    if(uLamp>.002){
      vec2 lp=(uPointer-.5)/uCover+.5;
      float lz=min(1.25,d(lp)+.32);
      vec2 delta=lp-p;
      vec3 lv=vec3(delta.x*uAspect,delta.y,(lz-z)*.52+.11);
      float ds=dot(lv,lv),ndl=max(dot(n,normalize(lv)),0.);
      float att=exp(-7.*ds)/(1.+18.*ds);
      float blocked=0.;
      if(fg<.5){for(int i=1;i<=6;i++){float t=float(i)/7.;blocked=max(blocked,smoothstep(.028,.10,d(p+delta*t)-mix(z,lz,t)));}}
      c+=c*vec3(1.,.96,.87)*uLamp*ndl*att*(1.-blocked*.76)*1.3;
      float spec=pow(max(dot(n,normalize(normalize(lv)+vec3(0.,0.,1.))),0.),20.);
      c+=vec3(.65,.73,.76)*spec*att*(1.-material.a)*uLamp*.025;
    }
    return c;
  }
  void main(){
    vec2 uv=(vUV-.5)/uCover+.5;
    float z=d(uv);
    float e=max(max(abs(d(uv+vec2(.003,0.))-z),abs(d(uv-vec2(.003,0.))-z)),max(abs(d(uv+vec2(0.,.005))-z),abs(d(uv-vec2(0.,.005))-z)));
    vec2 delta=uOffset*(1.-.8*smoothstep(.028,.158,e)),p=uv;
    for(int i=0;i<8;i++)p=mix(p,uv+delta*(d(p)-.4),.5);
    p=clamp(p,0.,1.);
    vec3 n=normalize(texture2D(uNormal,p).rgb*2.-1.);
    vec4 material=texture2D(uMaterial,p);
    vec3 c=shade(texture2D(uAlbedo,p).rgb,n,p,d(p),material,0.);
    vec2 fp=clamp(uv+uOffset*2.2,0.,1.);
    vec4 f=texture2D(uPillar,fp);
    vec3 fn=normalize(texture2D(uPillarNormal,fp).rgb*2.-1.);
    vec3 fc=shade(f.rgb,fn,fp,.995,vec4(0.,0.,0.,.9),1.);
    gl_FragColor=vec4(srgb(mix(c,fc,f.a)),1.);
  }`;
  function compile(type,str){const s=gl.createShader(type);gl.shaderSource(s,str);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
  const program=gl.createProgram();
  try{gl.attachShader(program,compile(gl.VERTEX_SHADER,vs));gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fs));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));}
  catch(e){console.warn('Rave GLSL',e);fallback(initial);return;}
  gl.useProgram(program);const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);const pos=gl.getAttribLocation(program,'pos');gl.enableVertexAttribArray(pos);gl.vertexAttribPointer(pos,2,gl.FLOAT,false,0,0);
  const un=name=>gl.getUniformLocation(program,name);
  let ready=false,lost=false;
  function texture(img,i){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.uniform1i(un(names[i]),i);}
  window.streetRenderer={get ready(){return ready&&!lost},draw({offset,pointer,lamp,music,redLevel=1,cover=1.08}){
    if(!ready||lost)return false;const beat=clamp(music[0]+music[1]*.22,0,1);gl.uniform2f(un('uOffset'),...offset);gl.uniform2f(un('uPointer'),...pointer);gl.uniform1f(un('uLamp'),lamp);gl.uniform1f(un('uBeat'),beat);gl.uniform1f(un('uRed'),redLevel);gl.uniform1f(un('uCover'),cover);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);data(initial,offset,lamp,redLevel*(1+beat*.20));return true;
  }};
  Promise.all(urls.map(image)).then(ims=>{ims.forEach(texture);const a=ims[0].width/ims[0].height;initial.width=Math.min(matchMedia('(max-width:700px)').matches?1200:1920,ims[0].width);initial.height=Math.round(initial.width/a);gl.viewport(0,0,initial.width,initial.height);gl.uniform1f(un('uAspect'),a);ready=true;initial.dataset.ready='true';initial.dataset.renderer='webgl';window.streetRenderer.draw({offset:[0,0],pointer:[.5,.5],lamp:0,music:[0,0,0]});initial.classList.add('ready');initial.parentElement.classList.add('webgl-ready');}).catch(e=>{console.warn('Rave texture load',e);fallback(initial);});
  initial.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;initial.classList.remove('ready');initial.parentElement.classList.remove('webgl-ready');fallback(initial);});
})();
