/* Canvas fallback: same central projection, per-pixel inverse-depth sampling. */
window.makeRailFallback=(old,stage)=>{
  const canvas=old.cloneNode(false);old.replaceWith(canvas);
  const ctx=canvas.getContext('2d',{alpha:false});if(!ctx)return;
  const sw=560,sh=995,sourceAspect=941/1672,f=1.15;
  let rgb,dep,norm,coeff,ready=false,frame,map,prev='',last=0,W=0,H=0,fx=1,fy=1;
  function getMap(src){return new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{const c=document.createElement('canvas');c.width=sw;c.height=sh;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,sw,sh);resolve(x.getImageData(0,0,sw,sh).data);};im.onerror=reject;im.src=src;});}
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const at=(u,v)=>clamp(Math.round(v*(sh-1)),0,sh-1)*sw+clamp(Math.round(u*(sw-1)),0,sw-1);
  const zAt=(i)=>3.1-2.0*dep[i*4]/255;
  const cone=(u,v,cx,cy,rx,ry)=>Math.exp(-2.3*((u-cx)**2/rx**2+(v-cy)**2/ry**2));
  const sources=[[.61,.20,.39,.57,.61,.065,1.55],[.145,.35,.28,.33,.128,.348,.6],[.23,.66,.34,.28,.21,.65,.5],[.82,.61,.33,.34,.82,.61,.55]];
  const colors=[[.96,.98,1.0],[1.05,.48,.38],[.55,.76,1.12],[.95,.91,.80]];
  function lightAt(u,v,i,s){
    const [cx,cy,rx,ry,sx,sy,r]=s,z=zAt(i),lz=zAt(at(sx,sy))-.38;
    const px=(u-.5)*sourceAspect*z/f,py=(.5-v)*z/f,dx=(sx-.5)*sourceAspect*lz/f-px,dy=(.5-sy)*lz/f-py,dz=lz-z;
    const len=Math.hypot(dx,dy,dz)||1,nx=norm[i*4]/127.5-1,ny=norm[i*4+1]/127.5-1,nz=norm[i*4+2]/127.5-1;
    return cone(u,v,cx,cy,rx,ry)*(.35+.65*Math.max(0,(nx*dx+ny*dy-nz*dz)/len))/(1+(len/r)**2)*1.28;
  }
  Promise.all(['rail-albedo.jpg','rail-depth.png','rail-normal.png'].map(n=>getMap('assets/'+n))).then(([r,d,n])=>{
    rgb=r;dep=d;norm=n;coeff=new Float32Array(sw*sh*4);
    for(let y=0;y<sh;y++)for(let x=0;x<sw;x++){const i=y*sw+x,u=x/(sw-1),v=y/(sh-1);for(let k=0;k<4;k++)coeff[i*4+k]=lightAt(u,v,i,sources[k]);}
    ready=true;canvas.classList.add('ready');stage.dataset.renderer='canvas-central';
  }).catch(()=>stage.dataset.renderer='static');
  window.railRenderer={draw({tilt,lights,original,ambient,cursor,fill,sweep=0}){
    if(!ready)return false;const now=performance.now();if(now-last<55)return true;last=now;
    const r=canvas.getBoundingClientRect();if(!r.width||!r.height)return false;const ratio=Math.min(1,650/Math.max(r.width,r.height));const w=Math.max(1,Math.round(r.width*ratio)),h=Math.max(1,Math.round(r.height*ratio));const ar=w/h;
    const key=[w,h,...tilt.map(v=>v.toFixed(2))].join(',');
    if(key!==prev){prev=key;W=w;H=h;canvas.width=W;canvas.height=H;frame=ctx.createImageData(W,H);map=new Uint32Array(W*H);fx=Math.min(1,ar/sourceAspect)/1.08;fy=Math.min(1,sourceAspect/ar)/1.08;
      const yaw=tilt[0]*.016,pitch=tilt[1]*.014,ca=Math.cos(yaw),sa=Math.sin(yaw),cb=Math.cos(pitch),sb=Math.sin(pitch);
      const ex=tilt[0]*.008,ey=-tilt[1]*.007;
      for(let yy=0;yy<H;yy++)for(let xx=0;xx<W;xx++){
        const u0=(xx/(W-1)-.5)*fx+.5,v0=(yy/(H-1)-.5)*fy+.5,rx=(u0-.5)*sourceAspect/f,ry=(.5-v0)/f;
        const ax=ca*rx+sa,az=-sa*rx+ca,by=cb*ry-sb*az,bz=sb*ry+cb*az;
        let u=u0,v=v0;for(let i=0;i<2;i++){const z=zAt(at(u,v));u=.5+(ex+ax*z/bz)*f/(z*sourceAspect);v=.5-(ey+by*z/bz)*f/z;}
        map[yy*W+xx]=at(u,v);
      }
    }
    const out=frame.data,px=(cursor[0]-.5)*fx+.5,py=(cursor[1]-.5)*fy+.5;
    for(let p=0;p<map.length;p++){
      const i=map[p],s=i*4,k=p*4,u=(i%sw)/(sw-1),v=Math.floor(i/sw)/(sh-1);
      let rr=ambient,gg=ambient,bb=ambient;
      for(let j=0;j<4;j++){const pan=j===0?(.65+.35*Math.max(0,1-Math.abs(u-(.59+sweep*.18))*2.5)):j===2?(.7+.3*Math.max(0,1-Math.abs(u-(.23+sweep*.13))*3)):1;const a=coeff[s+j]*lights[j]*pan;rr+=a*colors[j][0];gg+=a*colors[j][1];bb+=a*colors[j][2];}
      const lamp=fill>0?fill*cone(u,v,px,py,.19,.19)*.62:0;
      out[k]=original?rgb[s]:rgb[s]*(rr+lamp);out[k+1]=original?rgb[s+1]:rgb[s+1]*(gg+lamp);out[k+2]=original?rgb[s+2]:rgb[s+2]*(bb+lamp);out[k+3]=255;
    }
    ctx.putImageData(frame,0,0);stage.dataset.camera=tilt.map(x=>x.toFixed(3)).join(',');stage.dataset.lights=lights.map(x=>x.toFixed(3)).join(',');stage.dataset.projection='central-perspective-depth';return true;
  }};
};
