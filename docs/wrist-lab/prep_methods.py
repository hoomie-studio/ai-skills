"""先建立前處理影像，再用固定Sobel偵測器；不讀標註。"""
import cv2,numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
from parameter_methods import locate,outline
from edge_methods import edge_maps,trace

def dark_stretch(gray):
    lo,hi=np.percentile(gray[200:510,160:490],[5,95])
    return np.clip(70+(gray-lo)*150/max(hi-lo,1),0,255) if hi<160 else gray

def bilateral(gray,sigma):
    return cv2.bilateralFilter(gray.astype('float32'),9,sigma,3).astype(float)

def diffusion(gray,k,steps=6):
    # 差異大的鄰點傳遞較少；差異小的鄰點互相平滑。
    u=gray.copy()
    for _ in range(steps):
        p=np.pad(u,1,mode='edge');d=[p[:-2,1:-1]-u,p[2:,1:-1]-u,p[1:-1,:-2]-u,p[1:-1,2:]-u]
        u+=.18*sum(v*np.exp(-(v/k)**2) for v in d)
    return u

def preprocess(gray,mode,param):
    g=gray.astype(float)
    if mode=='gaussian':return gaussian_filter(dark_stretch(g),2)
    if mode=='bilateral':return bilateral(dark_stretch(g),param)
    if mode=='diffusion':return diffusion(dark_stretch(g),param)
    if mode=='background':
        g=gaussian_filter(dark_stretch(g),2)
        return np.clip(g+param*(g-gaussian_filter(g,15)),0,255)
    if mode=='unsharp':
        g=gaussian_filter(dark_stretch(g),2)
        return np.clip(g+param*(g-gaussian_filter(g,3)),0,255)
    if mode=='bilateral-unsharp':
        g=bilateral(dark_stretch(g),25)
        return np.clip(g+param*(g-gaussian_filter(g,3)),0,255)
    if mode=='bilateral-first':
        return dark_stretch(bilateral(g,param))
    if mode=='diffusion-unsharp':
        g=diffusion(dark_stretch(g),15)
        return np.clip(g+param*(g-gaussian_filter(g,3)),0,255)

def predict(gray,mode,param):
    soft=preprocess(gray,mode,param)
    center,r=locate(soft,[48,52,56,60,64,68],True,.2)
    maps=edge_maps(soft);masks=[]
    for shape in outline:
        p=trace(center+np.array(shape)*r/56,maps,'sobel',0)
        mask=Image.new('L',(650,650))
        ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1)
        masks.append(np.array(mask))
    return masks,soft,maps[2]
