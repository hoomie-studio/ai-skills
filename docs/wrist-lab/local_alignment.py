"""三骨各自對位：距離轉換、法向梯度、兩種證據共同評分。"""
import numpy as np,cv2
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from parameter_methods import locate,outline,adjust,margins,read
from diagnosis_methods import normal_vectors
def align_one(gray,vertices,edges,mode):
    # 先取等距輪廓點。三骨各自尋找小幅平移與尺度，不強迫共同移動。
    p=np.concatenate([np.linspace(a,b,8,endpoint=False) for a,b in zip(vertices,np.roll(vertices,-1,axis=0))])
    center=p.mean(0);normal=normal_vectors(p)
    moves=np.array([(dx,dy,s) for dx in range(-48,49,8) for dy in range(-48,49,8) for s in (.82,.91,1.,1.09,1.18)],float)
    q=center+(p-center)*moves[:,2,None,None]+moves[:,None,:2]
    # 距離場判斷模板輪廓離影像邊緣多遠；不需要老師標註。
    edge_distance=read(edges,q)
    chamfer=np.mean(np.minimum(edge_distance,12),axis=1)
    # 法向亮暗差捕捉骨內較亮、骨外較暗的方向資訊。
    inside=read(gray,q-6*normal)
    outside=read(gray,q+6*normal)
    contrast=np.clip(inside-outside,-35,35).mean(1)
    # 柔性相對位置限制：偏離原骨形越多，代價越大；不是固定禁止。
    prior=.7*((moves[:,0]/35)**2+(moves[:,1]/35)**2)+.6*((moves[:,2]-1)/.18)**2
    if mode=='chamfer':
        score=chamfer+prior
    elif mode=='gradient':
        score=-contrast/6+prior
    else:
        score=chamfer/2-contrast/8+prior
    idx=int(score.argmin());dx,dy,scale=moves[idx]
    return center+(vertices-center)*scale+[dx,dy],np.array([dx,dy]),scale

def predict(image,mode):
    gray=gaussian_filter(image.astype(float),2)
    center,radius=locate(gray,[48,52,56,60,64,68],True,.2)
    binary=cv2.Canny(gray.astype('uint8'),20,60)
    edge_distance=cv2.distanceTransform((binary==0).astype('uint8'),cv2.DIST_L2,5)
    masks=[]
    for i,shape in enumerate(outline):
        p=center+np.array(shape)*radius/56
        p,shift,scale=align_one(gray,p,edge_distance,mode)
        p=adjust(gray,p,18)
        if i==0:joint_center=center+shift;joint_radius=radius*scale
        mask=Image.new('L',(650,650));ImageDraw.Draw(mask).polygon(list(map(tuple,p.round().astype(int))),fill=1)
        masks.append(np.array(mask))
    # 關節搜尋帶由獨立對齊後的頭狀骨帶動；其餘量測規則不變。
    curves=margins(gray,joint_center,joint_radius,3,1.5,13)
    return masks,curves,joint_center,joint_radius
