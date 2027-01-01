// One photograph and aligned maps. No reconstructed geometry.
// All sampling happens in matching source UV space.
(() => {
  const canvas = document.getElementById('street-gl');
  if (!canvas) return;
  // Compatibility renderer: the exact same aligned maps are sampled on the CPU
  // when a browser has no WebGL context. Keep full-res artwork visible until ready.
  function startCanvasFallback(oldCanvas) {
    const target=oldCanvas.cloneNode(false);oldCanvas.replaceWith(target);
    const ctx=target.getContext('2d',{alpha:false});
    if(!ctx){target.dataset.ready='false';return;}
    const urls=['assets/night-city-color.jpg','assets/night-city-depth.png','assets/night-city-normal.png','assets/night-city-material.png'];
    const loadImage=url=>new Promise((resolve,reject)=>{const i=new Image();i.onload=()=>resolve(i);i.onerror=reject;i.src=url;});
    let prepared=false,last=0;
    let width,height,aspect,rgb,dep,nor,mat,out,edgeWeights,lastKey='';
    const clip=(x,a,b)=>Math.max(a,Math.min(b,x));
    const depthAt=(u,v)=>{
       const x=clip(Math.round(u*(width-1)),0,width-1),y=clip(Math.round(v*(height-1)),0,height-1);
       return dep[(y*width+x)*4]/255;
    };
    function maps(im){
      const cv=document.createElement('canvas');cv.width=width;cv.height=height;
      const c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(im,0,0,width,height);
      return c.getImageData(0,0,width,height).data;
    }
    window.streetRenderer={
      get ready(){return prepared},
      draw({offset,pointer,lamp,music}){
        if(!prepared)return false;
        const time=performance.now();if(time-last<85)return true;last=time;
        const [offX,offY]=offset,[cool,warm,windowLight]=music;
        const isNeutral=Math.abs(offX)+Math.abs(offY)<.0002&&lamp<.01&&cool+warm+windowLight<.01;
        if(isNeutral){target.classList.remove('ready');target.dataset.offset='0.0000,0.0000';target.dataset.light='0.000';target.dataset.ambience='0.000,0.000,0.000';return true;}
        target.classList.add('ready');
        const key=[offX,offY,lamp,cool,warm,windowLight,pointer[0],pointer[1]].map((v,i)=>v.toFixed(i<2?4:3)).join(',');
        if(key===lastKey)return true;lastKey=key;
        const px=(pointer[0]-.5)/1.045+.5,py=(pointer[1]-.5)/1.045+.5,lz=Math.min(1.27,depthAt(px,py)+.33);
        const buf=out.data;
        for(let y=0;y<height;y++){
          const v=(y/(height-1)-.5)/1.045+.5;
          for(let x=0;x<width;x++){
            const u=(x/(width-1)-.5)/1.045+.5;let pu=u,pv=v;
            const edgeIndex=Math.round(v*(height-1))*width+Math.round(u*(width-1));const edgeW=edgeWeights[edgeIndex];
            const mx=offX*edgeW,my=offY*edgeW;
            // Inverse displacement: near and far surfaces have different motion.
            for(let i=0;i<5;i++){const z=depthAt(pu,pv)-.52;pu=(pu+u+mx*z)*.5;pv=(pv+v+my*z)*.5;}
            const sx=clip(pu*(width-1),0,width-1),sy=clip(pv*(height-1),0,height-1);
            const ax=Math.floor(sx),ay=Math.floor(sy),bx=Math.min(ax+1,width-1),by=Math.min(ay+1,height-1);
            const tx=sx-ax,ty=sy-ay;
            const s0=(ay*width+ax)*4,s1=(ay*width+bx)*4,s2=(by*width+ax)*4,s3=(by*width+bx)*4;
            const si=(Math.round(sy)*width+Math.round(sx))*4,dst=(y*width+x)*4;
            const rMask=cool*mat[si]/255,gMask=warm*mat[si+1]/255,bMask=windowLight*mat[si+2]/255;
            let diffuse=0,spec=0;
            if(lamp>.012){
              const dx=px-pu,dy=py-pv;
              const z=dep[si]/255,lx=dx*aspect,ly=dy,lz2=(lz-z)*.52+.09,dist2=lx*lx+ly*ly+lz2*lz2;
              if(dist2<.34){
                const inv=1/Math.sqrt(dist2+.000001);
                const nx=nor[si]/127.5-1,ny=nor[si+1]/127.5-1,nz=nor[si+2]/127.5-1;
                const ndl=Math.max(0,(nx*lx+ny*ly+nz*lz2)*inv);
                let shadow=0;
                for(let k=1;k<=4;k++){const t=k/5;const occ=depthAt(pu+dx*t,pv+dy*t)-(z+(lz-z)*t);shadow=Math.max(shadow,clip((occ-.026)/.074,0,1));}
                const att=Math.exp(-7*dist2)/(1+20*dist2),vis=1-shadow*.8;
                diffuse=lamp*ndl*att*vis*.40;
                const smooth=1-mat[si+3]/255;
                spec=lamp*smooth*Math.pow(ndl,10)*att*vis*11;
              }
            }
            const fr=1+.28*(rMask*.57+gMask+bMask)+diffuse,fg=1+.28*(rMask*.88+gMask*.58+bMask*.79)+diffuse*.95,fb=1+.28*(rMask+gMask*.25+bMask*.50)+diffuse*.82;
            for(let k=0;k<3;k++){
              const top=rgb[s0+k]*(1-tx)+rgb[s1+k]*tx,bottom=rgb[s2+k]*(1-tx)+rgb[s3+k]*tx;
              buf[dst+k]=(top*(1-ty)+bottom*ty)*(k===0?fr:k===1?fg:fb)+spec;
            }
            buf[dst+3]=255;
          }
        }
        ctx.putImageData(out,0,0);
        target.dataset.offset=offset.map(x=>x.toFixed(4)).join(',');target.dataset.light=lamp.toFixed(3);target.dataset.ambience=music.map(x=>x.toFixed(3)).join(',');
        return true;
      }
    };
    Promise.all(urls.map(loadImage)).then(images=>{
      aspect=images[0].width/images[0].height;width=Math.min(matchMedia('(max-width:700px)').matches?720:1280,images[0].width);height=Math.round(width/aspect);
      target.width=width;target.height=height;
      [rgb,dep,nor,mat]=images.map(maps);out=ctx.createImageData(width,height);
      edgeWeights=new Float32Array(width*height);
      for(let y=0;y<height;y++)for(let x=0;x<width;x++){const at=(yy,xx)=>dep[(clip(yy,0,height-1)*width+clip(xx,0,width-1))*4]/255,z=at(y,x);let e=Math.max(Math.abs(at(y,x+5)-z),Math.abs(at(y,x-5)-z),Math.abs(at(y+4,x)-z),Math.abs(at(y-4,x)-z));let k=clip((e-.035)/.135,0,1);edgeWeights[y*width+x]=1-.78*k*k*(3-2*k);}
      prepared=true;target.dataset.ready='true';target.dataset.renderer='canvas2d';
      window.streetRenderer.draw({offset:[0,0],pointer:[.5,.5],lamp:0,music:[0,0,0]});
      target.parentElement.classList.add('webgl-ready');
    }).catch(e=>{target.dataset.ready='false';console.warn('Aligned-map fallback failed',e);});
  }
  let gl;try{gl=canvas.getContext('webgl',{alpha:false,antialias:false,powerPreference:'high-performance'});}catch(e){}
  if(!gl){startCanvasFallback(canvas);return;}
  const vs = `attribute vec2 aPosition;
  varying vec2 vUV;
  void main() { vUV = vec2(aPosition.x*.5+.5,.5-aPosition.y*.5); gl_Position=vec4(aPosition,0.,1.); }`;
  const fs = `precision highp float;
  varying vec2 vUV;
  uniform sampler2D uColor, uDepth, uNormal, uMaterial;
  uniform vec2 uOffset, uPointer;
  uniform float uLamp, uAspect;
  uniform vec3 uMusic;
  float depth(vec2 p) { return texture2D(uDepth,clamp(p,0.,1.)).r; }
  vec3 linearize(vec3 c) { return pow(max(c,vec3(0.)),vec3(2.2)); }
  vec3 display(vec3 c) { return pow(clamp(c,0.,1.),vec3(1./2.2)); }
  void main() {
    // Solve the inverse source coordinate with damped iterations.
    // A small overscan and restrained offset keep the outer edge out of view.
    vec2 uv=(vUV-.5)/1.045+.5;
    float d0=depth(uv);
    float edge=0.;
    edge=max(edge,abs(depth(uv+vec2(.004,0.))-d0));edge=max(edge,abs(depth(uv-vec2(.004,0.))-d0));
    edge=max(edge,abs(depth(uv+vec2(0.,.007))-d0));edge=max(edge,abs(depth(uv-vec2(0.,.007))-d0));
    vec2 move=uOffset*(1.-.78*smoothstep(.035,.17,edge));
    vec2 p=uv;
    for (int i=0;i<12;i++) {
      vec2 q=uv+move*(depth(p)-.52);
      p=mix(p,q,.48);
    }
    p=clamp(p,.001,.999);
    float z=depth(p);
    vec3 n=normalize(texture2D(uNormal,p).rgb*2.-1.);
    vec4 material=texture2D(uMaterial,p);
    vec3 rgb=linearize(texture2D(uColor,p).rgb);
    // Three prepainted contribution masks: cyan fluorescent, amber street light, distant windows.
    vec3 pulse=material.r*uMusic.x*vec3(.57,.88,1.)
              +material.g*uMusic.y*vec3(1.,.58,.25)
              +material.b*uMusic.z*vec3(1.,.79,.50);
    vec3 result=rgb*(1.+pulse*.6)+pulse*.007;
    // The cursor is a point light in front of the sampled surface. Relative depth gives
    // the displacement in the Z direction. The six samples approximate depth occlusion.
    if(uLamp>.002){
      vec2 lightUV=(uPointer-.5)/1.045+.5;
      float lightDepth=min(1.27,depth(lightUV)+.33);
      vec2 delta=lightUV-p;
      vec3 L=vec3(delta.x*uAspect,delta.y,(lightDepth-z)*.52+.09);
      float dist=length(L);
      vec3 dir=normalize(L);
      float ndl=max(dot(n,dir),0.);
      float att=exp(-7.0*dist*dist)/(1.+20.*dist*dist);
      float blocked=0.;
      for(int i=1;i<=6;i++){
        float t=float(i)/7.;
        float ray=mix(z,lightDepth,t);
        float occ=depth(p+delta*t)-ray;
        blocked=max(blocked,smoothstep(.026,.10,occ));
      }
      float vis=1.-blocked*.8;
      float spec=pow(max(dot(n,normalize(dir+vec3(0.,0.,1.))),0.),mix(48.,4.,material.a));
      vec3 lit=rgb*vec3(1.,.95,.82)*(ndl*att*.9)+vec3(.62,.78,.81)*spec*att*(1.-material.a)*.075;
      result+=uLamp*vis*lit;
    }
    gl_FragColor=vec4(display(result),1.);
  }`;
  function shader(type,src){
    const s=gl.createShader(type); gl.shaderSource(s,src); gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;
  }
  const program=gl.createProgram();
  try {
    gl.attachShader(program,shader(gl.VERTEX_SHADER,vs));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  } catch(err) { console.warn('Urban lighting:',err.message); startCanvasFallback(canvas);return; }
  gl.useProgram(program);
  const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
  const pos=gl.getAttribLocation(program,'aPosition');
  gl.enableVertexAttribArray(pos);gl.vertexAttribPointer(pos,2,gl.FLOAT,false,0,0);
  const un=name=>gl.getUniformLocation(program,name);
  const offset=un('uOffset'),ptr=un('uPointer'),lamp=un('uLamp'),music=un('uMusic'),aspect=un('uAspect');
  let ready=false, lost=false;
  const names=['uColor','uDepth','uNormal','uMaterial'];
  const urls=['assets/night-city-color.jpg','assets/night-city-depth.png','assets/night-city-normal.png','assets/night-city-material.png'];
  function image(url) {return new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=reject;im.src=url;});}
  function texture(img,i){
    const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.uniform1i(un(names[i]),i);
  }
  Promise.all(urls.map(image)).then(images=>{
    images.forEach(texture);
    const ratio=images[0].width/images[0].height;
    const width=Math.min(matchMedia("(max-width: 700px)").matches?960:1600,images[0].width);
    canvas.width=width;canvas.height=Math.round(width/ratio);
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.uniform1f(aspect,ratio);
    ready=true;canvas.dataset.ready='true';canvas.dataset.renderer='webgl';
    window.streetRenderer.draw({offset:[0,0],pointer:[.5,.5],lamp:0,music:[0,0,0]});
    canvas.classList.add('ready');canvas.parentElement.classList.add('webgl-ready');
  }).catch(err=>{console.warn('Urban map load failed',err);startCanvasFallback(canvas);});
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();lost=true;canvas.classList.remove('ready');canvas.parentElement.classList.remove('webgl-ready');canvas.dataset.ready='false';startCanvasFallback(canvas);});
  window.streetRenderer={
    get ready(){return ready&&!lost},
    draw({offset:delta,pointer, lamp:light, music:beat}){
      if(!ready||lost)return false;
      gl.uniform2f(offset,delta[0],delta[1]);gl.uniform2f(ptr,pointer[0],pointer[1]);
      gl.uniform1f(lamp,light);gl.uniform3f(music,beat[0],beat[1],beat[2]);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
      canvas.dataset.offset=delta.map(x=>x.toFixed(4)).join(',');canvas.dataset.light=light.toFixed(3);canvas.dataset.ambience=beat.map(x=>x.toFixed(3)).join(',');
      return true;
    }
  };
})();
