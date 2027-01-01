from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter
from pathlib import Path
import sys
src=Path(sys.argv[1]); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
W,H=1920,1080; SX,SY=W/1672,H/941
Y,X=np.mgrid[0:H,0:W].astype(np.float32);x,y=X/SX,Y/SY
source=np.asarray(Image.open(src).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)).astype(np.float32)/255
def mask(pts):
    m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon([(round(a*SX),round(b*SY)) for a,b in pts],fill=255)
    return np.asarray(m)>0
def ellipse(cx,cy,rx,ry):
    return np.exp(-2.4*((x-cx)/rx)**2-2.4*((y-cy)/ry)**2)
# Relative depth layout: urban backdrop, room enclosure, props, foreground column.
d=np.full((H,W),.42,np.float32);rough=np.full((H,W),.87,np.float32);nx=np.zeros_like(d);ny=np.zeros_like(d)
def surf(pts,value,r=.85,nxv=0,nyv=0):
    m=mask(pts);d[m]=value[m] if isinstance(value,np.ndarray) else value;rough[m]=r;nx[m]=nxv;ny[m]=nyv
# Exterior opening and distant city; road gets slightly nearer towards the opening.
surf([(225,225),(887,276),(887,637),(223,650)],.16,.88)
surf([(226,236),(454,262),(454,544),(226,555)],.11)
surf([(441,257),(702,264),(887,278),(887,557),(427,573)],.23)
surf([(226,547),(886,548),(886,631),(224,652)],np.clip(.16+(y-548)*.0020,.16,.36),.72,0,-.30)
# Overhead shutters and concrete right wall.
surf([(225,145),(890,208),(890,280),(225,230)],.47,.77,0,.10)
surf([(224,0),(1055,0),(1129,122),(892,221),(225,149)],np.clip(.85-y*.00135,.55,.86),.90,0,.43)
surf([(892,211),(1129,122),(1671,0),(1671,752),(1232,694),(889,619)],np.clip(.44+(x-890)*.00025,.43,.65),.88,-.29,0)
surf([(883,218),(976,184),(979,645),(883,626)],.55,.88,.12,0)
# Floor moves continuously nearer to camera.
surf([(226,648),(888,620),(1235,693),(1671,748),(1671,940),(225,940)],np.clip(.38+(y-615)*.00162,.39,.95),.74,0,-.47)
# Stair opening, stool, speaker boxes and caged light.
surf([(928,644),(939,580),(960,550),(964,512),(1011,506),(1044,533),(1023,573),(1011,650)],.69,.66)
surf([(1238,461),(1341,457),(1344,701),(1238,700)],.66,.64)
surf([(1336,383),(1458,374),(1463,502),(1336,503)],.70,.65)
surf([(1458,303),(1604,287),(1606,501),(1459,502)],.73,.63)
surf([(1337,503),(1614,503),(1622,757),(1343,751)],.74,.66)
surf([(1446,150),(1506,149),(1510,239),(1444,239)],.66,.49)
# Warm ceiling shade and wire.
surf([(570,83),(620,84),(632,110),(605,127),(562,118)],.72,.62)
# Foreground pillar is physically separate; full depth/normal include it, base layer does not.
edge=(225.0)*SX
alpha=np.clip((edge+.7-X)/1.4,0,1)
fg=alpha>.5
# Hidden background extension: mirror a short strip immediately behind the pillar.
# Only a narrow strip can be exposed due to the bounded displacement.
ix=np.clip(np.round(2*(edge+2)-np.arange(W)).astype(int),0,W-1)
hole=X<edge+2
d_bg=d.copy();rough_bg=rough.copy();nx_bg=nx.copy();ny_bg=ny.copy()
for field in [d_bg,rough_bg,nx_bg,ny_bg]:
    field[hole]=field[:,ix][hole]
d_full=d_bg.copy();d_full[fg]=.995
nx_full=nx_bg.copy();nx_full[fg]=.13;ny_full=ny_bg.copy();ny_full[fg]=0
# Red wall and lamp masks, independent of albedo.
red_area=ellipse(1465,191,220,180)
red_core=ellipse(1468,194,25,39)
warm_lamp=ellipse(596,113,42,25)
# Approximate removal of baked warm red spill: reduce chromatic excess, modestly brighten
# green and blue where the red-lit concrete has a neutral material. This is not a measured albedo.
albedo=source.copy()
r,g,b=source[...,0],source[...,1],source[...,2]
excess=np.maximum(0,r-np.maximum(g,b)-.035)
correction=red_area*(1-red_core)*.65
albedo[...,0]=np.clip(r-excess*correction,0,1)
albedo[...,1]=np.clip(g+excess*correction*.20,0,1)
albedo[...,2]=np.clip(b+excess*correction*.15,0,1)
bg=albedo.copy()
bg[hole]=albedo[:,ix][hole]
# Align every output with the source UV grid; soften depth only (not the photograph).
depth_bg=gaussian_filter(d_bg,2.4)
depth_full=gaussian_filter(d_full,2.4)
def gray(a,path):Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5),'L').save(out/path,optimize=True)
gray(depth_bg,'rave-bg-depth.png');gray(depth_full,'rave-depth.png')
def rgbjpg(a,path):Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5),'RGB').save(out/path,quality=93,optimize=True)
rgbjpg(albedo,'rave-albedo.jpg');rgbjpg(bg,'rave-bg-albedo.jpg')
def normal(depth,colors,tx,ty,path):
    luma=colors@np.array([.2126,.7152,.0722],np.float32)
    detail=gaussian_filter(luma,1.2)-gaussian_filter(luma,4.2)
    dy,dx=np.gradient(depth+detail*.046)
    vec=np.stack([np.clip(-dx*28+gaussian_filter(tx,1.5),-.82,.82),np.clip(-dy*28+gaussian_filter(ty,1.5),-.82,.82),np.ones_like(nx)],axis=-1)
    vec/=np.linalg.norm(vec,axis=-1,keepdims=True)
    Image.fromarray(np.uint8(np.clip(vec*.5+.5,0,1)*255+.5),'RGB').save(out/path,optimize=True)
normal(depth_full,albedo,nx_full,ny_full,'rave-normal.png')
normal(depth_bg,bg,nx_bg,ny_bg,'rave-bg-normal.png')
rgba=np.dstack([albedo,alpha]);rgba[alpha<=0,:3]=0
Image.fromarray(np.uint8(np.clip(rgba,0,1)*255+.5),'RGBA').save(out/'rave-pillar.png',optimize=True)
# RGB channels store separate masks (red lamp center / red wall contribution / warm lamp), alpha roughness.
packed=np.stack([red_core,red_area,warm_lamp,gaussian_filter(rough_bg,2)],axis=-1)
Image.fromarray(np.uint8(np.clip(packed,0,1)*255+.5),'RGBA').save(out/'rave-material.png',optimize=True)
# Verify neutral compositing and exact texture dimensions.
reconstructed=bg*(1-alpha[...,None])+albedo*alpha[...,None]
diff=np.abs(reconstructed-albedo)
print('neutral composite error outside anti-alias edge',float(diff[~((alpha>0)&(alpha<1))].mean()))
print('full map depth samples',[(name,round(float(depth_full[int(py*SY),int(px*SX)]),3)) for name,px,py in [('column',100,450),('speaker',1500,600),('street',500,400),('floor',800,880)]])
for path in sorted(out.glob('rave-*')):
    with Image.open(path) as im:print(path.name,im.size,im.mode,path.stat().st_size)
