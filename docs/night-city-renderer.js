// One photograph and aligned maps. No reconstructed geometry.
// All sampling happens in matching source UV space.
(() => {
  const canvas = document.getElementById('street-gl');
  if (!canvas) return;
  const gl = canvas.getContext('webgl', {alpha:false, antialias:false, powerPreference:'high-performance'});
  if (!gl) return;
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
    vec2 p=uv;
    for (int i=0;i<12;i++) {
      vec2 q=uv+uOffset*(depth(p)-.52);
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
  } catch(err) { console.warn('Urban lighting:',err.message); return; }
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
    ready=true;canvas.dataset.ready='true';
    window.streetRenderer.draw({offset:[0,0],pointer:[.5,.5],lamp:0,music:[0,0,0]});
    canvas.classList.add('ready');canvas.parentElement.classList.add('webgl-ready');
  }).catch(err=>console.warn('Urban map load failed',err));
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();lost=true;canvas.classList.remove('ready');canvas.parentElement.classList.remove('webgl-ready');canvas.dataset.ready='false';});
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
