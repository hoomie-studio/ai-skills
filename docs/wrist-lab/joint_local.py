"""依原始影像跨關節剖面分析，兩處關節採不同單一搜尋條件。"""
import numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from parameter_methods import locate,directions,read,distance
def margins(gray,center,radius,variant,valley_weight=.35,strong_weight=.7):
    curves=[]
    for j,(start,end,width) in enumerate([(185,105,10),(98,43,12)]):
        u=directions(np.linspace(start,end,41));r=np.arange(radius-26,radius+27)
        profiles=read(gray,center+r[:,None]*u[:,None,:])
        profiles=gaussian_filter1d(profiles,2,axis=0)
        slope=np.gradient(profiles,axis=1)
        a,b=np.triu_indices(len(r),k=4);gap=b-a;mid=(r[a]+r[b])/2
        left=-slope[:,a];right=slope[:,b]
        score=left+right
        if variant=='valley' and j==0:
            # 舟狀側：暗谷率高。候選關節縫中央應比兩側亮骨暗。
            summed=np.c_[np.zeros(len(profiles)),np.cumsum(profiles,axis=1)]
            center_gray=(summed[:,b]-summed[:,a+1])/np.maximum(b-a-1,1)
            shoulder_left=profiles[:,np.maximum(a-3,0)]
            shoulder_right=profiles[:,np.minimum(b+3,len(r)-1)]
            dark=np.minimum(shoulder_left,shoulder_right)-center_gray
            score+=valley_weight*dark
        if variant=='asymmetric' and j==1:
            # 月狀側：兩側暗谷條件不總是成立。容許一側梯度較弱。
            score=2*(strong_weight*np.maximum(left,right)+(1-strong_weight)*np.minimum(left,right))
        # 固定原有位置及寬度約束，讓本輪差異只來自新增單一條件。
        score-=((mid-radius)/13)**2+((gap-width)/1.5)**2
        pick=score.argmax(1)
        for side in [r[a[pick]],r[b[pick]]]:
            smooth=gaussian_filter1d(side.astype(float),2)
            curves.append(center+smooth[:,None]*u)
    return curves
def predict(image,variant,valley_weight=.35,strong_weight=.7):
    gray=gaussian_filter(image.astype(float),2)
    center,radius=locate(gray,[48,52,56,60,64,68],True,.2)
    return margins(gray,center,radius,variant,valley_weight,strong_weight)
