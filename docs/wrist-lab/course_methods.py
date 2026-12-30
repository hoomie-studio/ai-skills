"""課堂方法：Sobel、Canny、局部 Otsu。只讀原始影像與通用骨形。"""
import numpy as np
import cv2
from scipy.ndimage import map_coordinates, gaussian_filter1d
from PIL import Image, ImageDraw

BONES = ('Capitate','Scaphoid','Lunate')
# 通用粗骨形，比例以頭狀骨半徑 56 像素為基準。
SHAPES = [
 [(-45,-75),(0,-102),(60,-105),(60,-80),(43,-25),(45,15),
 (28,40),(0,51),(-27,46),(-46,25),(-50,0)],
 [(-130,25),(-116,-8),(-85,-35),(-60,-30),(-52,-5),(-17,10),
 (-10,50),(-20,88),(-50,87),(-95,65)],
 [(-28,38),(0,25),(33,28),(82,76),(80,100),(40,113),(0,107),(-29,77)]]

def read(image,points):
    return map_coordinates(image,[points[...,1],points[...,0]],order=1)

def locate(gray):
    # 固定搜尋範圍，以暗關節縫自動定位；沿用獨立 Astra 既有定位基準。
    x,y=np.meshgrid(np.arange(285,366,3),np.arange(280,386,3))
    centers=np.stack([x,y],axis=-1)
    a=np.deg2rad(np.arange(40,191,5))
    normal=np.stack([np.cos(a),np.sin(a)],axis=-1)
    best=-np.inf
    for r in (48,52,56,60,64,68):
        p=centers[:,:,None,:]+r*normal
        contrast=read(gray,p-10*normal)+read(gray,p+10*normal)-2*read(gray,p)
        score=np.clip(contrast,-15,35).mean(axis=2)
        score-=((x-325)/22)**2+((y-345)/34)**2
        if score.max()>best:
            best=score.max()
            center=centers[np.unravel_index(score.argmax(),score.shape)]
            radius=r
    return center,radius

def fill_polygon(p):
    mask=Image.new('L',(650,650))
    ImageDraw.Draw(mask).polygon([tuple(x) for x in p.round().astype(int)],fill=1)
    return np.asarray(mask,dtype='uint8')

def predict(image, method):
    # 課堂：先做高斯平滑，再找影像不連續的位置。
    gray=cv2.GaussianBlur(image,(0,0),2).astype(float)
    center,radius=locate(gray)
    smooth=gray.astype('uint8')
    # Sobel 二方向灰階微分；Canny 產生二值邊緣圖。
    sx=cv2.Sobel(smooth,cv2.CV_64F,1,0,ksize=3)
    sy=cv2.Sobel(smooth,cv2.CV_64F,0,1,ksize=3)
    canny=cv2.Canny(smooth,20,60)
    masks={}
    for bone,shape in zip(BONES,SHAPES):
        vertices=center+np.array(shape)*radius/56
        p=np.concatenate([np.linspace(a,b,8,endpoint=False) for a,b in zip(vertices,np.roll(vertices,-1,axis=0))])
        if method=='otsu':
            # 每一骨各自的概略範圍中，以 Otsu 分成亮/暗兩類。
            # 這是區域亮度分割，沒有把骨邊逐點移動。
            prior=fill_polygon(p)
            roi=cv2.dilate(prior,np.ones((25,25),np.uint8))
            threshold,_=cv2.threshold(smooth[roi>0],0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
            mask=((smooth>threshold)&(roi>0)).astype('uint8')
            masks[bone]=mask
            continue
        tangent=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
        normal=np.column_stack([tangent[:,1],-tangent[:,0]])
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        offsets=np.arange(-20,21)
        q=p[:,None,:]+offsets[:,None]*normal[:,None,:]
        if method=='sobel':
            # 外法向由亮到暗的變化，取最大的下降梯度。
            score=-(read(sx,q)*normal[:,0,None]+read(sy,q)*normal[:,1,None])
            score/=max(np.abs(score).max(),1)
            score-=.12*(offsets/20)**2
        else:
            # Canny：選距離原輪廓最近的已偵測邊緣，無邊緣時保留原點。
            edge=read(canny.astype(float),q)
            score=np.where(edge>100,1-.02*np.abs(offsets),-.02*np.abs(offsets))
        shift=offsets[score.argmax(axis=1)].astype(float)
        # 平滑相鄰位移：主動輪廓的內部平滑能量概念，非完整模型。
        shift=gaussian_filter1d(shift,2,mode='wrap')
        masks[bone]=fill_polygon(p+shift[:,None]*normal)
    return masks
