import sys,json,itertools
from pathlib import Path
import cv2,numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from PIL import Image,ImageDraw
from prep_methods import preprocess
from parameter_methods import locate,outline,read,bones
from edge_methods import edge_maps,trace
def cross_trace(poly,main_maps,other_maps,w):
 gx,gy,*_=main_maps; bx,by,*_=other_maps
 p=np.concatenate([np.linspace(a,b,8,endpoint=False) for a,b in zip(poly,np.roll(poly,-1,axis=0))])
 tan=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0);normal=np.column_stack([tan[:,1],-tan[:,0]]);normal/=np.linalg.norm(normal,axis=1)[:,None]
 offsets=np.arange(-20,21);q=p[:,None,:]+offsets[:,None]*normal[:,None,:]
 primary=-(read(gx,q)*normal[:,0,None]+read(gy,q)*normal[:,1,None])
 secondary=-(read(bx,q)*normal[:,0,None]+read(by,q)*normal[:,1,None])
 # 補強主圖的弱邊；兩個方向都由亮到暗，且主要梯度不足4時才增加能量。
 support=np.maximum(secondary-primary,0)*(primary>0)*(primary<4)
 score=gaussian_filter1d(primary+w*support,1.3,axis=0,mode='wrap')-(offsets/18)**2
 shift=gaussian_filter1d(offsets[score.argmax(axis=1)].astype(float),2,mode='wrap')
 return p+shift[:,None]*normal
def predict(gray,key):
 g=preprocess(gray,'gaussian',0);b=preprocess(gray,'bilateral',25)
 if key=='bilateral-edge-fusion':main=b;maps=edge_maps(b)
 elif key=='gauss-bilateral':main=g;maps=edge_maps(g);alt=edge_maps(b)
 else:main=g;maps=edge_maps(g);alt=edge_maps(preprocess(gray,'unsharp',.25))
 c,r=locate(main,[48,52,56,60,64,68],True,.2);out=[]
 for s in outline:
  poly=c+np.array(s)*r/56
  p=trace(poly,maps,'both',1) if key=='bilateral-edge-fusion' else cross_trace(poly,maps,alt,.5)
  mask=Image.new('L',(650,650));ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1);out.append(np.array(mask))
 return out