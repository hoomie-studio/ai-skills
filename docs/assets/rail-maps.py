from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path
ROOT=Path(__file__).parent/'assets'
im=Image.open('/tmp/underground-rail.png').convert('RGB')
W,H=im.size
im.save(ROOT/'rail-albedo.jpg',quality=94,subsampling=0)
y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=W; y/=H
# depth is inverse distance: near = white. Planes are traced in image coordinates.
d=np.clip(.12+.30*np.abs(x-.5)+.20*(1-y),0,1)
def plane(points,value):
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon([(round(a*W),round(b*H)) for a,b in points],fill=255)
    a=np.asarray(m,dtype=np.float32)/255
    global d
    d=d*(1-a)+value*a
# Far vault, pillars, elevated walkways, central monolith, separate near canopy/platform.
plane([(0,.0),(.30,0),(.32,.66),(.18,.76),(0,.80)],.66)
plane([(.19,0),(.38,0),(.39,.68),(.30,.70),(.27,.49)],.56)
plane([(.89,0),(1,0),(1,.78),(.88,.67)],.60)
plane([(.44,.321),(.705,.263),(.71,.681),(.431,.684)],.43)
plane([(0,.42),(.32,.56),(.32,.615),(0,.56)],.79)
plane([(0,.68),(.37,.717),(.36,.78),(0,.94)],.88)
plane([(.82,.59),(1,.51),(1,.72),(.82,.665)],.57)
# Floor grows nearer as it approaches camera.
m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon([(0,int(.70*H)),(int(.43*W),int(.68*H)),(int(.71*W),int(.68*H)),(W,int(.71*H)),(W,H),(0,H)],fill=255)
a=np.asarray(m)/255
floor=np.clip(.42+1.65*(y-.68),.42,.97)
d=d*(1-a)+floor*a
# Near platform slab and hanging lantern are in front of the floor.
plane([(0,.70),(.34,.71),(.36,.76),(0,.92)],.92)
plane([(.12,.17),(.14,.17),(.14,.323),(.163,.351),(.153,.361),(.095,.361),(.089,.348),(.117,.324)],.82)
depth=Image.fromarray(np.uint8(np.clip(d,0,1)*255)).filter(ImageFilter.GaussianBlur(4))
depth.save(ROOT/'rail-depth.png')
# Depth gradients describe geometry; low-level luminance relief adds surface texture.
d=np.asarray(depth,dtype=np.float32)/255
l=np.asarray(im.convert('L'),dtype=np.float32)/255
l=np.asarray(Image.fromarray(np.uint8(l*255)).filter(ImageFilter.GaussianBlur(1.6)),dtype=np.float32)/255
dy,dx=np.gradient(d);ly,lx=np.gradient(l)
nx=-dx*12-lx*1.15;ny=-dy*12-ly*1.15;nz=np.ones_like(nx)
norm=np.sqrt(nx*nx+ny*ny+nz*nz)
normal=np.stack([nx/norm,ny/norm,nz/norm],-1)
Image.fromarray(np.uint8((normal*.5+.5)*255)).save(ROOT/'rail-normal.png')
print(W,H)
