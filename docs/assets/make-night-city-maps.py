from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter
from pathlib import Path
import sys
# Usage: python make-night-city-maps.py night-city-color.jpg output-directory
source_path=Path(sys.argv[1])
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
W,H=960,540
SX,SY=W/1672,H/941
Y,X=np.mgrid[0:H,0:W].astype(np.float32);x,y=X/SX,Y/SY
d=np.full((H,W),.045,np.float32)
rough=np.full((H,W),.92,np.float32)
normal_x=np.zeros_like(d);normal_y=np.zeros_like(d)
def mask(pts):
    m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon([(round(a*SX),round(b*SY)) for a,b in pts],fill=255)
    return np.asarray(m)>0
def surf(pts,value,r=.86,nx=0,ny=0):
    m=mask(pts);d[m]=value[m] if isinstance(value,np.ndarray) else value;rough[m]=r;normal_x[m]=nx;normal_y[m]=ny
# The values are hand-annotated relative depth, not metric distance.
# Sky and high-rise silhouette; roofs behind the nearer parapet.
surf([(950,430),(1040,372),(1120,366),(1180,326),(1230,373),(1260,310),(1310,360),(1570,212),(1580,520),(925,540)],.13)
surf([(375,198),(422,195),(425,685),(373,688)],.43)
surf([(430,362),(505,330),(620,359),(683,304),(804,329),(825,347),(931,340),(954,550),(432,628)],.25)
surf([(435,476),(582,472),(835,506),(1000,526),(1004,628),(438,629)],.32,.88)
surf([(938,448),(1028,418),(1196,430),(1294,403),(1408,364),(1578,377),(1578,627),(940,627)],.29,.86)
surf([(1040,472),(1270,478),(1323,509),(1526,487),(1564,524),(1575,626),(1034,633)],.35,.88)
# tanks and a nearer roof edge
surf([(782,432),(829,429),(839,478),(785,483)],.38,.54)
surf([(1250,420),(1324,409),(1328,467),(1258,482)],.37,.54)
# Ground plane and parapet are nearer than the exterior roofscape.
surf([(372,687),(1577,697),(1671,785),(1671,940),(0,940),(0,845)],np.clip(.55+(y-692)*.00159,.52,.98),.39,0,-.49)
surf([(375,625),(1577,620),(1577,705),(375,689)],.59,.88,0,.02)
surf([(640,581),(691,582),(691,692),(642,691)],.64,.85)
surf([(1207,588),(1285,587),(1286,700),(1207,701)],.63,.85)
surf([(375,589),(1577,588),(1577,601),(375,600)],.62,.76)
# Close structural openings, top beam, wall and utility pipe.
surf([(0,0),(468,0),(615,160),(375,195),(0,315)],np.clip(.96-y*.0011,.74,.98),.89,0,.37)
surf([(471,0),(1671,0),(1671,159),(615,186),(614,153)],.78,.87,0,.08)
surf([(0,0),(375,182),(373,767),(0,940)],np.clip(.97-x*.00050,.79,.98),.90,.43,0)
surf([(310,188),(376,182),(375,768),(315,773)],.83,.86,0,.03)
surf([(1574,48),(1671,20),(1671,784),(1577,787)],.83,.88,-.13,0)
surf([(0,612),(325,565),(338,590),(0,657)],.98,.57,.03,-.20)
# Fine depth transitions. Preserve the original photo unblurred.
depth=gaussian_filter(d,1.25)
Image.fromarray(np.uint8(np.clip(depth,0,1)*255+.5),'L').save(out/'night-city-depth.png',optimize=True)
source=np.asarray(Image.open(source_path).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)).astype(np.float32)/255
lum=source@np.array([.2126,.7152,.0722],np.float32)
# The original image supplies a mild high-frequency relief estimate, not a measured normal.
detail=gaussian_filter(lum,.95)-gaussian_filter(lum,3.2)
dy,dx=np.gradient(gaussian_filter(depth,.9)+detail*.042)
nx=-dx*17+gaussian_filter(normal_x,1.1);ny=-dy*17+gaussian_filter(normal_y,1.1)
norm=np.stack((np.clip(nx,-.9,.9),np.clip(ny,-.9,.9),np.ones_like(nx)),axis=-1)
norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
Image.fromarray(np.uint8(np.clip(norm*.5+.5,0,1)*255+.5),'RGB').save(out/'night-city-normal.png',optimize=True)
# Use separate light contribution masks tied to actual fluorescent and warm light sources.
def ellipse(cx,cy,rx,ry,theta=0):
    C,S=np.cos(theta),np.sin(theta);u=(x-cx)*C+(y-cy)*S;v=-(x-cx)*S+(y-cy)*C
    return np.exp(-2.6*(u/rx)**2-2.6*(v/ry)**2)
cool=np.maximum.reduce([ellipse(200,111,146,15,.60),ellipse(179,191,155,183)*.72,
                        ellipse(284,53,210,57)*.36,ellipse(324,875,174,150)*.50])
amber=np.maximum.reduce([ellipse(580,502,14,14),ellipse(575,545,107,92)*.65,ellipse(580,756,49,130)*.52])
windows=np.maximum.reduce([ellipse(878,370,12,16),ellipse(1549,357,11,13),ellipse(1268,350,13,30)*.5])
packed=np.stack([cool,amber,windows,np.clip(gaussian_filter(rough,1),0,1)],axis=-1)
Image.fromarray(np.uint8(np.clip(packed,0,1)*255+.5),'RGBA').save(out/'night-city-material.png',optimize=True)
# Consecutive maps of the same source UV grid.
print('depth samples',[(name,round(float(depth[int(py*SY),int(px*SX)]),3)) for name,px,py in [('sky',1050,260),('far building',950,450),('parapet',800,650),('near floor',800,900),('near wall',150,550)]])
print('files',[(p.name,p.stat().st_size) for p in out.glob('night-city-*.png')])
