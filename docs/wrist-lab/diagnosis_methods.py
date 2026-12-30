"""由誤差分布提出的三種傳統影像處理延伸。預測只讀灰階影像。"""
import numpy as np
import cv2
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from parameter_methods import locate,outline,adjust,margins,read,bones,distance
def normal_vectors(p):
    tangent=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
    n=np.column_stack([tangent[:,1],-tangent[:,0]])
    n/=np.linalg.norm(n,axis=1)[:,None]
    if np.mean(np.sum(n*(p-p.mean(0)),axis=1))<0:n=-n
    return n

def global_region_alignment(gray,center,radius):
    # 三個骨形保持相對位置，在原估計附近一起平移與縮放。
    # 用骨內／骨外亮度均值與區域波動來選擇整組位置。
    img=cv2.resize(gray.astype('float32'),(325,325))/255
    def score(x,y,r):
        values=[]
        for shape in outline:
            points=((np.array(shape)*r/56+[x,y])/2).round().astype('int32')
            mask=np.zeros(img.shape,np.uint8);cv2.fillPoly(mask,[points],1)
            ring=(cv2.dilate(mask,np.ones((11,11),np.uint8))>0)&(mask==0)
            inside=img[mask>0];outside=img[ring]
            values.append((inside.mean()-outside.mean())/(np.sqrt(inside.var()+outside.var())+.03))
        # 保持合理的小幅位移；若區域統計沒有明顯支持，就不移動。
        penalty=.08*((x-center[0])**2+(y-center[1])**2)/24**2+.05*((r-radius)/8)**2
        return np.mean(values)-penalty
    base=score(*center,radius);best=(base,*center,radius)
    for dx in (-24,-12,0,12,24):
      for dy in (-24,-12,0,12,24):
       for dr in (-6,0,6):
        x,y=center+[dx,dy];r=radius+dr
        result=score(x,y,r)
        if result>best[0]:best=(result,x,y,r)
    if best[0]-base<.04:return center,radius
    return np.array(best[1:3]),best[3]

def region_active_contour(gray,p):
    # Chan–Vese區域能量的簡化延伸：比較候選邊界內外的亮度統計。
    # 不只找梯度最大點；低反差位置以相鄰點平滑限制變形。
    offsets=np.arange(-12,13)
    for _ in range(2):
        n=normal_vectors(p);q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
        profile=read(gray,q)/255
        inside=profile[:,:5].mean(1);outside=profile[:,-5:].mean(1)
        diff=inside-outside
        inner_error=(profile-inside[:,None])**2
        outer_error=(profile-outside[:,None])**2
        cost=np.cumsum(inner_error,axis=1)+np.cumsum(outer_error[:,::-1],axis=1)[:,::-1]
        cost+=.08*(offsets/12)**2
        shift=offsets[cost.argmin(1)].astype(float)
        shift[diff<.025]=0
        shift=gaussian_filter1d(shift,1.5,mode='wrap')
        p=p+shift[:,None]*n
    return p

def adaptive_edge_stop(gray,p):
    # 從每條法向剖面的局部亮度決定停止位置，而非固定全圖閾值。
    n=normal_vectors(p);offsets=np.arange(-14,15)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    profile=read(gray,q)
    inside=np.median(profile[:,:5],axis=1);outside=np.median(profile[:,-5:],axis=1)
    contrast=inside-outside
    threshold=outside+.5*contrast
    # 從亮骨向暗區的相對門檻交越點，且梯度必須方向正確。
    crossing=(profile[:,:-1]>=threshold[:,None])&(profile[:,1:]<threshold[:,None])
    slope=profile[:,:-1]-profile[:,1:]
    score=np.where(crossing,slope/np.maximum(contrast[:,None],5)-.025*np.abs(offsets[:-1]),-100)
    idx=score.argmax(1);shift=offsets[idx].astype(float)+.5
    shift[(contrast<5)|(~crossing.any(1))]=0
    shift=gaussian_filter1d(shift,2,mode='wrap')
    return p+shift[:,None]*n

def predict(gray,variant):
    gray=gaussian_filter(gray.astype(float),2)
    center,radius=locate(gray,[48,52,56,60,64,68],True,.2)
    if variant in ('global','global_region','global_adaptive'):
        center,radius=global_region_alignment(gray,center,radius)
    masks=[]
    for shape in outline:
        p=center+np.array(shape)*radius/56
        p=adjust(gray,p,18)
        if variant in ('region','global_region'):
            p=region_active_contour(gray,p)
        if variant in ('adaptive','global_adaptive'):
            p=adaptive_edge_stop(gray,p)
        mask=Image.new('L',(650,650));ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1)
        masks.append(np.array(mask))
    curves=margins(gray,center,radius,3,1.5,13)
    return masks,curves,center,radius
