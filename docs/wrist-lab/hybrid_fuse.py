"""不同課堂方法的遮罩與關節面融合；只以標註評分，不將標註送入預測。"""
import numpy as np,cv2
def fuse_mask(masks, anchor, mode, strength):
    # 每種方法的遮罩由原始影像獨立推算；anchor 為開發集選出的主要圓弧方法。
    others=np.stack(masks)
    main=others[anchor]
    vote=others.sum(0)
    if mode=='vote':
        return vote>=3
    if mode=='weighted':
        # 主要方法有較高票數，其餘方法仍共同決定邊界。
        return vote+(strength-1)*main >= (len(masks)+strength-1)/2
    if mode=='band':
        # 保留主要骨形，只在原輪廓附近的狹窄範圍允許其他方法修正。
        inside=cv2.distanceTransform(main.astype('uint8'),cv2.DIST_L2,3)
        outside=cv2.distanceTransform((~main).astype('uint8'),cv2.DIST_L2,3)
        near=np.maximum(inside,outside)<=strength
        return np.where(near,vote>=3,main)
    # 距離場：骨內為正、骨外為負，融合骨邊的相對位置。
    fields=[]
    for m in masks:
        fields.append(cv2.distanceTransform(m.astype('uint8'),cv2.DIST_L2,3)-
                      cv2.distanceTransform((~m).astype('uint8'),cv2.DIST_L2,3))
    return np.sum(fields,axis=0)+(strength-1)*fields[anchor]>=0

def resample(points,n=41):
    p=np.asarray(points,float)
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return np.column_stack([np.interp(np.linspace(0,distance[-1],n),distance,p[:,j]) for j in (0,1)])

def fuse_curve(curves,anchor,weight):
    # 將各方法曲線以等弧長重採樣，方向對齊主要輪廓，再平均座標。
    p=resample(curves[anchor])
    aligned=[]
    for curve in curves:
        q=resample(curve)
        if np.linalg.norm(q[0]-p[0])+np.linalg.norm(q[-1]-p[-1]) > np.linalg.norm(q[-1]-p[0])+np.linalg.norm(q[0]-p[-1]):
            q=q[::-1]
        aligned.append(q)
    return (np.sum(aligned,axis=0)+(weight-1)*p)/(len(curves)+weight-1)


# 關節面融合：只在曲線方向對齊後進行。
def fuse_joint(curves, anchor, mode, strength):
    p = resample(curves[anchor])
    aligned = []
    for curve in curves:
        q = resample(curve)
        if np.linalg.norm(q[0]-p[0])+np.linalg.norm(q[-1]-p[-1]) > np.linalg.norm(q[-1]-p[0])+np.linalg.norm(q[0]-p[-1]):
            q = q[::-1]
        aligned.append(q)
    a = np.array(aligned)
    if mode == 'median':
        return np.median(a, axis=0)
    if mode == 'gate':
        agree = np.linalg.norm(a-p, axis=2).mean(axis=1) <= strength
        return a[agree].mean(0)
    return (a.sum(0)+(strength-1)*p)/(len(a)+strength-1)
