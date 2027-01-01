"""Aligned approximate depth, normals and lighting masks for a generated 2.5D scene."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy.ndimage import distance_transform_edt
from pathlib import Path
p=Path(__file__).resolve().parent
src=Image.open(p/'aftersound-room.jpg').convert('RGB')
w,h=src.size; assert (w,h)==(1672,941)
a=np.asarray(src).astype(np.float32)/255
X,Y=np.meshgrid(np.arange(w),np.arange(h))
def mask(points,blur=0):
 im=Image.new('L',(w,h));ImageDraw.Draw(im).polygon(points,fill=255)
 return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),dtype=np.float32)/255
def layer(z,v,m):return z*(1-m)+v*m
z=np.full((h,w),.28,np.float32)
z=layer(z,.08,mask([(756,378),(966,378),(966,589),(756,589)],1.5))
z=layer(z,np.clip(.31+.54*(1-Y/350),.30,.85),mask([(0,0),(1671,0),(1671,195),(0,195)],2))
z=layer(z,np.clip(.9-.6*X/380,.3,.9),mask([(0,193),(260,193),(260,741),(0,741)],2))
z=layer(z,np.clip(.3+.6*(X-1420)/252,.3,.9),mask([(1420,193),(1671,193),(1671,741),(1420,741)],2))
z=layer(z,np.clip(.58+.38*(Y-740)/201,.58,.96),mask([(0,741),(1671,741),(1671,940),(0,940)],2))
z=layer(z,.68,mask([(274,485),(348,485),(348,365),(594,359),(594,485),(649,485),(649,741),(274,741)],1.8))
z=layer(z,.68,mask([(1087,489),(1125,489),(1125,365),(1364,365),(1364,489),(1450,489),(1450,741),(1087,741)],1.8))
z=layer(z,.62,mask([(658,696),(706,696),(708,605),(1024,605),(1024,696),(1081,696),(1081,742),(658,742)],2))
z=layer(z,.49,mask([(223,241),(1446,240),(1446,291),(223,291)],1.5))
# Foreground columns are actually independent transparent objects.
fg=np.maximum(mask([(53,0),(147,0),(146,720),(137,743),(50,743)],1.25),mask([(1521,0),(1611,0),(1617,737),(1600,746),(1516,746)],1.25))
f=fg>.45;_,inds=distance_transform_edt(f,return_indices=True)
bg=a.copy();bg[f]=a[inds[0][f],inds[1][f]]
zb=z.copy();zb[f]=z[inds[0][f],inds[1][f]]
zf=layer(z,.99,fg)
def normal(d,pixels):
 d=np.asarray(Image.fromarray(np.uint8(d*255)).filter(ImageFilter.GaussianBlur(2.4)),dtype=np.float32)/255
 dy,dx=np.gradient(d)
 lum=np.asarray(Image.fromarray(np.uint8((pixels@np.array([.2126,.7152,.0722]))*255)).filter(ImageFilter.GaussianBlur(1.3)),dtype=np.float32)/255
 ly,lx=np.gradient(lum)
 n=np.stack([-dx*18-lx*.55,-dy*18-ly*.55,np.ones_like(dx)],axis=2);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6)
 return np.minimum(255,(np.uint8(np.clip(n*.5+.5,0,1)*255+.5).astype(np.uint16)+2)//4*4).astype(np.uint8)
def gray(v,n):Image.fromarray(np.uint8(np.clip(v,0,1)*255+.5)).save(p/n,optimize=True)
Image.fromarray(np.uint8(bg*255+.5)).save(p/'aftersound-bg-albedo.jpg',quality=93,subsampling=0)
gray(zb,'aftersound-bg-depth.png');gray(zf,'aftersound-depth.png')
Image.fromarray(normal(zb,bg)).save(p/'aftersound-bg-normal.png',optimize=True)
Image.fromarray(normal(zf,a)).save(p/'aftersound-normal.png',optimize=True)
rgba=np.dstack([np.uint8(a*255+.5),np.uint8(fg*255+.5)]);rgba[rgba[:,:,3]==0,:3]=0
Image.fromarray(rgba).save(p/'aftersound-pillar.png',optimize=True)
def e(cx,cy,sx,sy):return np.exp(-.5*((X-cx)/sx)**2-.5*((Y-cy)/sy)**2)
redcore=e(856,309,22,25)
redzone=(e(856,309,140,105)*.9+e(859,848,78,145)*.27)*(1-fg)
bluezone=np.maximum.reduce([e(444,316,140,124),e(1253,316,140,124),e(409,763,157,64)*.8,e(1291,763,157,64)*.8])*(1-fg)
Image.fromarray(np.uint8(np.clip(np.dstack([redcore,redzone,bluezone,np.full_like(X,.8,dtype=float)]),0,1)*255+.5),'RGBA').save(p/'aftersound-material.png',optimize=True)
print('aligned',w,h)
