"""課堂邊緣偵測：先建立一張邊緣能量圖，再搜尋封閉骨輪廓。"""
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from PIL import Image,ImageDraw
from parameter_methods import locate,outline,read,margins

def prepare(gray,mode):
    # 影像特徵低亮度才拉伸，正常曝光維持原始值。
    gray=gray.astype(float)
    lo,hi=np.percentile(gray[200:510,160:490],[5,95])
    if mode=='dark' and hi<160:
        gray=np.clip(70+(gray-lo)*150/max(hi-lo,1),0,255)
    return gaussian_filter(gray,2)

def edge_maps(soft):
    # Sobel尋找灰階變化；Canny保留細邊；較大尺度梯度補看較模糊邊緣。
    image=np.uint8(np.clip(soft,0,255))
    gx=cv2.Sobel(soft,cv2.CV_64F,1,0,ksize=3)/8
    gy=cv2.Sobel(soft,cv2.CV_64F,0,1,ksize=3)/8
    magnitude=np.hypot(gx,gy)
    coarse=gaussian_filter(soft,2)
    bx=cv2.Sobel(coarse,cv2.CV_64F,1,0,ksize=3)/8
    by=cv2.Sobel(coarse,cv2.CV_64F,0,1,ksize=3)/8
    canny=cv2.Canny(image,20,40)>0
    distance=cv2.distanceTransform((~canny).astype('uint8'),cv2.DIST_L2,5)
    proximity=np.exp(-distance**2/8)
    return gx,gy,magnitude,bx,by,canny,proximity

def trace(poly,maps,mode,weight):
    gx,gy,mag,bx,by,canny,near=maps
    p=np.concatenate([np.linspace(a,b,8,endpoint=False) for a,b in zip(poly,np.roll(poly,-1,axis=0))])
    tangent=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
    normal=np.column_stack([tangent[:,1],-tangent[:,0]])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    offsets=np.arange(-20,21)
    q=p[:,None,:]+offsets[:,None]*normal[:,None,:]
    # 沿預測外法線由亮到暗，有方向一致性的Sobel能量。
    main=-(read(gx,q)*normal[:,0,None]+read(gy,q)*normal[:,1,None])
    coarse=-(read(bx,q)*normal[:,0,None]+read(by,q)*normal[:,1,None])
    near_edge=read(near,q)
    if mode=='canny':
        energy=near_edge*5
    elif mode=='sobel':
        energy=main
    elif mode=='multi':
        energy=coarse
    else:
        # 主邊保留；在主證據偏弱、方向一致時補上鄰近Canny或粗尺度梯度。
        # 先融合邊緣能量，再選擇一條封閉輪廓，不投票既有分割遮罩。
        support=np.maximum(0,coarse-main)
        if mode=='canny-sobel':
            support=np.maximum(0,2.5*near_edge-main)*np.clip(main,0,1)
        elif mode=='both':
            support+=np.maximum(0,2.5*near_edge-main)*np.clip(main,0,1)
        energy=main+weight*support
    score=gaussian_filter1d(energy,1.3,axis=0,mode='wrap')-(offsets/18)**2
    shift=gaussian_filter1d(offsets[score.argmax(axis=1)].astype(float),2,mode='wrap')
    return p+shift[:,None]*normal

def predict(gray,mode,weight=0,pre='dark'):
    soft=prepare(gray,pre)
    # 固定解剖先驗定位，不用標註或檔名。定位在前處理之後進行。
    center,r=locate(soft,[48,52,56,60,64,68],True,.2)
    maps=edge_maps(soft)
    masks=[]
    for shape in outline:
        poly=center+np.array(shape)*r/56
        p=trace(poly,maps,mode,weight)
        mask=Image.new('L',(650,650))
        ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1)
        masks.append(np.array(mask))
    # 第二題保持原圖五段基準不混入分割結果。
    original=gaussian_filter(gray.astype(float),2)
    jc,jr=locate(original,[48,52,56,60,64,68],True,.8)
    return masks,margins(original,jc,jr,3,3,10)
