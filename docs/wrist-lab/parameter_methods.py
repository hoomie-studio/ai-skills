"""只讀灰階影像。座標順序一律為水平 x、向下 y。"""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

bones = ['Capitate','Scaphoid','Lunate']
faces = ['C1','S1','C2','L2']
pairs = ['capitate_scaphoid','capitate_lunate']
# 以頭狀骨圓頭為原點，手繪三個粗略多邊形。保留投影重疊。
outline = [
 [(-45,-75),(0,-102),(60,-105),(60,-80),(43,-25),(45,15),
  (28,40),(0,51),(-27,46),(-46,25),(-50,0)],
 [(-130,25),(-116,-8),(-85,-35),(-60,-30),(-52,-5),(-17,10),
  (-10,50),(-20,88),(-50,87),(-95,65)],
 [(-28,38),(0,25),(33,28),(82,76),(80,100),(40,113),(0,107),(-29,77)]]

def directions(degrees):
    a = np.deg2rad(degrees)
    return np.stack([np.cos(a),np.sin(a)],axis=-1)

def read(gray, points):
    # 非整數位置用相鄰像素內插
    return map_coordinates(gray,[points[...,1],points[...,0]],order=1)

def locate(gray, radii, balanced, balance_weight=.8):
    # 掃過圓心位置，找兩旁亮、中間暗的下半圓弧
    x,y = np.meshgrid(np.arange(285,366,3),np.arange(280,386,3))
    centers = np.stack([x,y],axis=-1)
    u = directions(np.arange(40,191,5))
    best = -np.inf
    for r in radii:
        p = centers[:,:,None,:] + r*u
        contrast = read(gray,p-10*u)+read(gray,p+10*u)-2*read(gray,p)
        # 限制單一強邊的影響，偏好接近畫面中央的位置
        score = np.clip(contrast,-15,35).mean(axis=2)
        if balanced:
            # 五段都應看見暗縫。把最弱一段也納入評分。
            sections = np.clip(contrast[...,:30],-15,35).reshape(*x.shape,5,6)
            score += balance_weight*sections.mean(axis=-1).min(axis=-1)
        score -= ((x-325)/22)**2 + ((y-345)/34)**2
        if score.max()>best:
            best = score.max()
            center = centers[np.unravel_index(score.argmax(),score.shape)]
            radius = r
    return center,radius

def adjust(gray, polygon, edge_width=12):
    # 沿順時針多邊形的外法線找由亮轉暗的位置
    p = np.concatenate([np.linspace(a,b,8,endpoint=False)
                        for a,b in zip(polygon,np.roll(polygon,-1,axis=0))])
    tangent = np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
    normal = np.column_stack([tangent[:,1],-tangent[:,0]])
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    offsets = np.arange(-20,21)
    q = p[:,None,:]+offsets[:,None]*normal[:,None,:]
    intensity = read(gray,q)
    fall = -np.gradient(intensity,axis=1)
    score = gaussian_filter1d(fall,1.3,axis=0,mode='wrap')-(offsets/edge_width)**2
    shift = gaussian_filter1d(offsets[score.argmax(axis=1)].astype(float),2,mode='wrap')
    return p+shift[:,None]*normal

def margins(gray, center, radius, mode, gap_penalty=3, center_penalty=10):
    curves = []
    for start,end,width in [(185,105,10),(98,43,12)]:
        u = directions(np.linspace(start,end,41))
        r = np.arange(radius-26,radius+27)
        profiles = read(gray,center+r[:,None]*u[:,None,:])
        # 相鄰方向平均，抑制骨內紋理
        profiles = gaussian_filter1d(profiles,2,axis=0)
        slope = np.gradient(profiles,axis=1)
        if mode==0:
            # 逐側找最陡的下降與上升
            left = r[:26][(-slope[:,:26]).argmax(axis=1)]
            right = r[27:][slope[:,27:].argmax(axis=1)]
        else:
            # 同時看兩側。間距及中點離預期越遠，扣分越多
            a,b = np.triu_indices(len(r),k=4)
            gap = b-a
            mid = (r[a]+r[b])/2
            score = slope[:,b]-slope[:,a]-((mid-radius)/center_penalty)**2
            score -= ((gap-width)/(6 if mode==1 else gap_penalty))**2
            pick = score.argmax(axis=1)
            left,right = r[a[pick]],r[b[pick]]
        for side in [left,right]:
            smooth = gaussian_filter1d(side.astype(float),2)
            curves.append(center+smooth[:,None]*u)
    return curves

def predict(gray,mode=3,balance_weight=.8,edge_width=12,gap_penalty=3,center_penalty=10):
    soft = gaussian_filter(gray.astype(float),2)
    center,radius = locate(soft,[56] if mode==0 else [48,52,56,60,64,68],mode==3,balance_weight)
    masks = []
    for shape in outline:
        p = center + np.array(shape)*radius/56
        if mode>=2:
            p = adjust(soft,p,edge_width)
        mask = Image.new('L',(650,650))
        ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1)
        masks.append(np.array(mask))
    return masks,margins(soft,center,radius,mode,gap_penalty,center_penalty),center,radius

def sample(p):
    length = np.linalg.norm(np.diff(p,axis=0),axis=1)
    arc = np.r_[0,length.cumsum()]
    steps = np.arange(0,arc[-1]+1e-9,0.5)
    return np.column_stack([np.interp(steps,arc,v) for v in p.T])

def distance(p,q):
    a,b = sample(p),sample(q)
    return (cKDTree(a).query(b)[0].mean()+cKDTree(b).query(a)[0].mean())/2

