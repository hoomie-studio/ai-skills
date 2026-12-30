"""傳統影像處理：獨立分割三塊腕骨，從預測輪廓量測兩處關節間隙。
預測只接收灰階影像；GT 與參考 JSW 由 evaluate.py 在預測之後讀取。
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.optimize import minimize
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

BONES = ("Capitate", "Scaphoid", "Lunate")
# 概略掌側腕骨分布。這是手工描述的通用形狀先驗，
# 不是任何 GT 遮罩或醫師標註，也不依影像檔名改變。
SHAPES = {
    "Capitate": [(282,264),(305,249),(337,253),(360,274),(372,309),
                 (360,347),(348,375),(332,394),(312,404),(291,400),
                 (277,385),(272,351),(274,321),(272,292)],
    "Scaphoid": [(201,356),(209,335),(237,321),(257,313),(271,323),
                 (276,347),(270,368),(282,391),(274,407),(255,414),
                 (231,400),(210,383)],
    "Lunate": [(270,410),(292,406),(317,416),(345,415),(366,402),
               (381,413),(382,433),(367,451),(338,458),(309,452),
               (284,444),(270,431)]
}

# 第二輪：觀察少量開發例的投影重疊後，修正通用的大形狀假設。
# 這些多邊形由人手概略畫出，不是從任何 GT 檔案讀取或複製。
SHAPES_WIDE = {
    "Capitate": [(282,268),(306,252),(348,248),(377,249),(389,268),
                 (378,301),(366,341),(356,372),(337,392),(312,404),
                 (291,399),(277,383),(274,352),(277,325),(273,294)],
    "Scaphoid": [(188,349),(204,329),(236,317),(257,307),(275,324),
                 (278,345),(302,353),(315,373),(307,407),(290,433),
                 (264,424),(231,411),(206,389),(187,371)],
    "Lunate": [(274,415),(279,391),(303,374),(331,373),(351,381),
                (380,402),(398,422),(401,444),(378,461),(345,465),
                (310,458),(287,445)]
}

# 每組參數對所有影像一致，讓版本之間可以公平比較。
METHODS = {
    "A0": dict(name="固定輪廓直接套上原圖", pose=False, radius=0, edge=0, smooth=0),
    "A1": dict(name="移動、旋轉與縮放整組輪廓", pose=True, radius=0, edge=0, smooth=0),
    "B1": dict(name="整組對齊後找骨邊（±12 px）", pose=True, radius=12, edge=.8, smooth=3),
    "B2": dict(name="整組對齊後找骨邊（±20 px）", pose=True, radius=20, edge=1.0, smooth=3),
    "B3": dict(name="整組對齊後找骨邊（±30 px）", pose=True, radius=30, edge=1.2, smooth=3),
    "C1": dict(name="整組對齊後沿暗縫找邊", pose=True, radius=22, edge=.5, smooth=4),
    "C2": dict(name="整組對齊後同時找骨邊與暗縫", pose=True, radius=22, edge=1.0, smooth=4),
    "D0": dict(name="擴大骨形，允許投影重疊", pose=False, radius=0, edge=0, smooth=0, wide=True),
    "D1": dict(name="依重疊骨形找骨邊（±12 px）", pose=False, radius=12, edge=.8, smooth=4, wide=True),
    "D2": dict(name="依重疊骨形找骨邊（±20 px）", pose=False, radius=20, edge=1., smooth=4, wide=True),
    "D3": dict(name="依重疊骨形找暗縫（±20 px）", pose=False, radius=20, edge=.45, smooth=4, wide=True),
    "D4": dict(name="小幅對齊整組後找骨邊", pose="tight", radius=12, edge=.8, smooth=4, wide=True),
    "D5": dict(name="每塊骨頭單獨對齊後找骨邊", pose="local", radius=12, edge=.8, smooth=4, wide=True),
    "E1": dict(name="連續搜尋兩處關節暗縫（±22 px）", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(22,8,0.6)),
    "E2": dict(name="擴大關節暗縫搜尋（±36 px）", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,13,.35)),
    "E3": dict(name="小幅對齊後找兩處關節暗縫", pose="tight", radius=12, edge=.8, smooth=4, wide=True, seam=(26,10,.65)),
    "E4": dict(name="放寬關節縫兩側的找邊距離", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,16,.35,"weak")),
    "E5": dict(name="暗縫兩側達 60% 亮度的位置", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,16,.35,"rel60")),
    "E6": dict(name="暗縫兩側達 75% 亮度的位置", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,16,.35,"rel75")),
    "E7": dict(name="暗縫兩側達 90% 亮度的位置", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,16,.35,"rel90")),
    "G1": dict(name="沿暗縫分兩次修正骨邊", pose=False, radius=14, edge=.45, smooth=4, wide=True, second=8),
    "G2": dict(name="沿暗縫修正骨邊（±28 px）", pose=False, radius=28, edge=.45, smooth=5, wide=True),
    "G3": dict(name="沿暗縫修正骨邊（±10 px）", pose=False, radius=10, edge=.45, smooth=3, wide=True),
    "H1": dict(name="三塊腕骨連續搜尋骨邊（DP）", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H1"),
    "H2": dict(name="僅月狀骨改為連續搜尋邊界", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H2"),
    "H3": dict(name="先平移月狀骨再逐點找邊", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H3"),
    "H4": dict(name="先平移月狀骨再連續找邊", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H4"),
    "H5": dict(name="月狀骨平移與旋轉再連續找邊", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H5"),
    "H6": dict(name="參考頭狀骨位移，對齊月狀骨再找邊", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H6"),
    "H7": dict(name="放寬月狀骨對齊的位移限制", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H7"),
    "H8": dict(name="三骨連續找邊，月狀骨先平移", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H8"),
    "J1": dict(name="以連續分割頭狀骨定位兩處關節縫", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H1", seam=(36,16,.35,"rel60")),
    "J2": dict(name="兩處關節縫分別使用 60% 與 75% 亮度", pose=False, radius=12, edge=.8, smooth=4, wide=True, seam=(36,16,.35,"rel60","rel75")),
    "J3": dict(name="以連續分割定位，兩縫分別用 60% 與 75% 亮度", pose=False, radius=28, edge=.45, smooth=5, wide=True, refined="H1", seam=(36,16,.35,"rel60","rel75")),
}

def load_gray(path):
    """以分位數拉伸亮度，減少不同曝光的影響。"""
    x = np.asarray(Image.open(path).convert("L"), dtype=float)
    lo, hi = np.percentile(x, [1, 99])
    return np.clip((x-lo) / max(hi-lo, 1), 0, 1)

def closed_curve(vertices, n=96):
    """等弧長取樣後，用週期樣條得到封閉輪廓。"""
    p = np.asarray(vertices, dtype=float)
    if np.linalg.norm(p[0]-p[-1]) > 0:
        p = np.vstack([p, p[0]])
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t = np.linspace(0, length[-1], n, endpoint=False)
    return CubicSpline(length, p, bc_type="periodic")(t)

def outward(p):
    """順時針輪廓的切線轉 90 度，得到指向骨外的單位法向量。"""
    tangent = np.roll(p,-1,axis=0) - np.roll(p,1,axis=0)
    n = np.stack([tangent[:,1], -tangent[:,0]], axis=1)
    n /= np.maximum(np.linalg.norm(n,axis=1,keepdims=True), 1e-6)
    # 檢查方向；確保指向輪廓外部。
    if np.mean(np.sum(n*(p-p.mean(axis=0)),axis=1)) < 0:
        n = -n
    return n

def sample(img, p):
    """線性插值讀取小數座標上的影像亮度。"""
    return map_coordinates(img,[p[...,1],p[...,0]],order=1,mode="nearest")

def affine(p, params):
    """平移、旋轉、等比例縮放整組腕骨。"""
    dx,dy,scale,angle = params
    a=np.deg2rad(angle)
    r=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    center=np.array([303.,357.])
    return (p-center)@r.T*scale+center+[dx,dy]

def align_pose(img, shapes, tight=False):
    """搜尋使輪廓內較亮、輪廓外較暗的共通腕骨位置。"""
    g=gaussian_filter(img,2.4)
    pts=np.vstack([p[::4] for p in shapes.values()])
    normals=np.vstack([outward(p)[::4] for p in shapes.values()])
    inner,outer=pts-6*normals,pts+6*normals
    def loss(q):
        pin,pout,p=affine(inner,q),affine(outer,q),affine(pts,q)
        inside=sample(g,pin)
        contrast=inside-sample(g,pout)
        # 開放搜尋位置，但保留形狀與圖心附近的合理限制。
        dx,dy,scale,angle=q
        prior=.005*((dx/50)**2+(dy/40)**2+((scale-1)/.2)**2+(angle/15)**2)
        dark=sample(g,p)
        return -np.mean(contrast+.22*(inside-dark)) + prior
    if tight:
        # 只允許小位移；避免抓到相鄰骨頭的強邊界。
        bounds=[(-24,24),(-24,24),(.88,1.12),(-9,9)]
        def tight_loss(q):
            dx,dy,scale,angle=q
            return loss(q)+.02*((dx/24)**2+(dy/24)**2+((scale-1)/.12)**2+(angle/9)**2)
        fit=minimize(tight_loss,(0,0,1,0),method="Powell",bounds=bounds,
                     options={"maxiter":20,"xtol":.4,"ftol":1e-4})
        return fit.x
    centers=[]
    for dx in (-36,0,36):
        for dy in (-32,0,32):
            for scale in (.90,1.04,1.16):
                q=(dx,dy,scale,0)
                centers.append((loss(q),q))
    best=min(centers)[1]
    bounds=[(-65,65),(-65,65),(.76,1.26),(-20,20)]
    fit=minimize(loss,best,method="Powell",bounds=bounds,
                 options={"maxiter":20,"xtol":.4,"ftol":1e-4})
    return fit.x

def normal_search(img,p,radius,edge,smooth,regularizer=.035):
    """沿每個輪廓點的法線搜尋骨邊，平滑位移避免鋸齒。"""
    n=outward(p)
    offsets=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    g=gaussian_filter(img,1.4)
    inside=sample(g,q-4*n[:,None,:])
    outside=sample(g,q+4*n[:,None,:])
    middle=sample(g,q)
    # 邊界內較亮、邊界外較暗；暗縫位在輪廓附近。
    # 位移代價不讓一個強反差點把整個骨頭拉錯位置。
    score=edge*(inside-outside)+(.45 if edge>=.8 else 1.15)*(inside-middle)
    score-=regularizer*(offsets/radius)**2
    d=offsets[np.argmax(score,axis=1)].astype(float)
    # 同一輪廓相鄰位移須連續。平滑後重新取樣。
    d=gaussian_filter1d(d,smooth,mode="wrap")
    return p+d[:,None]*n

def normal_dp(img,p,radius=28,edge=.45,smooth=2,regularizer=.035,step_penalty=.018,max_step=6):
    """沿輪廓法線看亮暗變化，動態規劃選出連續的骨邊。"""
    n=outward(p)
    offsets=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    g=gaussian_filter(img,1.4)
    inside=sample(g,q-4*n[:,None,:]); outside=sample(g,q+4*n[:,None,:])
    middle=sample(g,q)
    score=edge*(inside-outside)+(.45 if edge>=.8 else 1.15)*(inside-middle)
    score-=regularizer*(offsets/radius)**2
    # 輪廓首尾相接，前後各延伸 8 點，防止第一點出現突變。
    score=np.vstack((score[-8:],score,score[:8]))
    diff=np.abs(offsets[:,None]-offsets[None,:])
    transition=step_penalty*diff/2
    transition[diff>max_step]=np.inf
    cost=-score[0]
    trace=np.zeros(score.shape,dtype=int)
    for i in range(1,len(score)):
        options=cost[:,None]+transition
        trace[i]=options.argmin(axis=0)
        cost=-score[i]+options.min(axis=0)
    index=int(cost.argmin())
    path=[index]
    for i in range(len(score)-1,0,-1):
        index=int(trace[i,index])
        path.append(index)
    d=offsets[np.array(path[::-1][8:-8])].astype(float)
    d=gaussian_filter1d(d,smooth,mode="wrap")
    return p+d[:,None]*n

def locate_bone(img,p,max_x=48,max_y=48,regularizer=.025):
    """先整塊平移骨形，再找暗縫；比較候選位置的輪廓亮暗反差。"""
    g=gaussian_filter(img,2)
    p0=p[::3]; n=outward(p)[::3]
    # 每 6 像素試一個位置，保留通用骨形；不讀真值。
    dx=np.arange(-max_x,max_x+1,6);dy=np.arange(-max_y,max_y+1,6)
    shift=np.array([(x,y) for x in dx for y in dy],dtype=float)
    q=p0[None,:,:]+shift[:,None,:]
    inside=sample(g,q-5*n);outside=sample(g,q+5*n);middle=sample(g,q)
    contrast=np.mean(.45*(inside-outside)+1.15*(inside-middle),axis=1)
    prior=regularizer*((shift[:,0]/max_x)**2+(shift[:,1]/max_y)**2)
    return p+shift[np.argmax(contrast-prior)]

def locate_bone_rot(img,p,angle_choices=(-18,-9,0,9,18),max_x=48,max_y=48,regularizer=.025):
    """平移及小幅旋轉一塊骨形；先找最大整體邊界對比，再修輪廓。"""
    g=gaussian_filter(img,2)
    dx=np.arange(-max_x,max_x+1,6);dy=np.arange(-max_y,max_y+1,6)
    shift=np.array([(x,y) for x in dx for y in dy],dtype=float)
    prior=regularizer*((shift[:,0]/max_x)**2+(shift[:,1]/max_y)**2)
    candidates=[]
    for a in angle_choices:
        theta=np.deg2rad(a);rot=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
        q0=(p-p.mean(0))@rot.T+p.mean(0)
        n=outward(q0)[::3]
        q=q0[None,::3,:]+shift[:,None,:]
        inside=sample(g,q-5*n);outside=sample(g,q+5*n);middle=sample(g,q)
        score=np.mean(.45*(inside-outside)+1.15*(inside-middle),axis=1)-prior-.006*(a/18)**2
        i=int(np.argmax(score));candidates.append((score[i],q0+shift[i]))
    return max(candidates,key=lambda v:v[0])[1]

def predict_refined(image,key):
    """改良候選：連續尋找骨邊；月狀骨另試平移定位。"""
    base={b:closed_curve(SHAPES_WIDE[b]) for b in BONES}
    if key=="H1":
        return {b:normal_dp(image,p) for b,p in base.items()}
    if key=="H8":
        shapes={b:normal_dp(image,p) for b,p in base.items()}
        p=locate_bone(image,base["Lunate"])
        shapes["Lunate"]=normal_dp(image,p,radius=20)
        return shapes
    shapes={b:normal_search(image,p,28,.45,5,.035) for b,p in base.items()}
    p=base["Lunate"]
    if key=="H2":
        shapes["Lunate"]=normal_dp(image,p)
    elif key=="H3":
        shapes["Lunate"]=normal_search(image,locate_bone(image,p),16,.45,4)
    elif key=="H4":
        shapes["Lunate"]=normal_dp(image,locate_bone(image,p),radius=20)
    elif key=="H5":
        shapes["Lunate"]=normal_dp(image,locate_bone_rot(image,p),radius=20)
    elif key=="H6":
        shift=shapes["Capitate"].mean(0)-base["Capitate"].mean(0)
        shapes["Lunate"]=normal_dp(image,locate_bone(image,p+shift,max_x=36,max_y=36),radius=20)
    elif key=="H7":
        shapes["Lunate"]=normal_dp(image,locate_bone(image,p,regularizer=.010),radius=20)
    return shapes


def predict(image, key, pose=None):
    """只接受原始影像與方法代號，回傳三個獨立封閉輪廓。"""
    spec=METHODS[key]
    if "refined" in spec:
        return predict_refined(image,spec["refined"])
    shapes={b:closed_curve((SHAPES_WIDE if spec.get("wide") else SHAPES)[b]) for b in BONES}
    chosen_pose=spec["pose"]
    if chosen_pose is True or chosen_pose=="tight":
        pose = align_pose(image,shapes,tight=(chosen_pose=="tight")) if pose is None else pose
        shapes={b:affine(p,pose) for b,p in shapes.items()}
    if chosen_pose=="local":
        g=gaussian_filter(image,2)
        for b,p in shapes.items():
            normals=outward(p)
            def loss(q):
                q=np.asarray(q)
                inside=sample(g,p+q-5*normals)
                outside=sample(g,p+q+5*normals)
                return -(inside-outside).mean()+.025*np.sum((q/20)**2)
            fit=minimize(loss,(0,0),method="Powell",bounds=[(-24,24),(-24,24)])
            shapes[b]=p+fit.x
    if spec["radius"]:
        shapes={b:normal_search(image,p,spec["radius"],spec["edge"],spec["smooth"],
                                .035 if spec.get("wide") else .018)
                for b,p in shapes.items()}
    if spec.get("second"):
        shapes={b:normal_search(image,p,spec["second"],spec["edge"],spec["smooth"])
                for b,p in shapes.items()}
    return shapes

def mask_from_curve(points, shape):
    """封閉輪廓填滿成二值遮罩；不同骨頭可彼此重疊。"""
    h,w=shape
    mask=Image.new("1",(w,h))
    ImageDraw.Draw(mask).polygon([tuple(x) for x in points],fill=1)
    return np.asarray(mask,dtype=bool)

def resample_curve(points, step=.5):
    """沿曲線弧長以 0.5 px 等距取樣（老師指定公式）。"""
    p=np.asarray(points,dtype=float)
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    keep=np.r_[True,np.diff(length)>1e-8]
    length,p=length[keep],p[keep]
    if len(p)<2:
        raise ValueError("輪廓點不足，不能量測 JSW")
    t=np.arange(0,length[-1]+1e-8,step)
    return np.column_stack([np.interp(t,length,p[:,j]) for j in (0,1)])

def jsw(a,b):
    """雙向最近點距離平均，單位像素。"""
    a,b=resample_curve(a),resample_curve(b)
    return float((cKDTree(b).query(a)[0].mean()+cKDTree(a).query(b)[0].mean())/2)

def facing_arc(p, other, fraction=.70):
    """取面向相鄰骨頭的連續邊界，再截取中段量測範圍。"""
    n=outward(p); axis=other.mean(axis=0)-p.mean(axis=0)
    axis/=max(np.linalg.norm(axis),1e-8)
    face=n@axis
    dist=cKDTree(other).query(p)[0]
    # 面向相鄰骨頭且距離近的點，當作關節面的中心。
    rank=dist+22*(1-face)
    center=int(np.argmin(rank))
    # 向兩端延伸，遇到法線偏離方向便停止。
    left=right=center
    for _ in range(len(p)//3):
        j=(left-1)%len(p)
        if face[j]<-.08 or dist[j]>dist[center]+30: break
        left=j
    for _ in range(len(p)//3):
        j=(right+1)%len(p)
        if face[j]<-.08 or dist[j]>dist[center]+30: break
        right=j
    indices=[left]
    while indices[-1]!=right and len(indices)<len(p):
        indices.append((indices[-1]+1)%len(p))
    arc=p[indices]
    # 保留中段，避免關節端點造成最近距離偏高。
    if len(arc)>5:
        cut=int((1-fraction)*len(arc)/2)
        arc=arc[cut:len(arc)-cut]
    return arc if len(arc)>=2 else p[[(center-1)%len(p),center,(center+1)%len(p)]]

def joint_contours(shapes, fraction=.70):
    """從預測骨頭輪廓，找出兩組相對關節面。"""
    c,s,l=(shapes[b] for b in BONES)
    return {"C1":facing_arc(c,s,fraction),"S1":facing_arc(s,c,fraction),
            "C2":facing_arc(c,l,fraction),"L2":facing_arc(l,c,fraction)}


def seam_path(image, points, radius, penalty):
    """沿預設的關節搜尋帶，找出連續的暗色路徑。

    動態規劃：每步可以往左右移動少量像素；以累積代價
    選擇一條明暗合理而且連續的曲線。
    """
    p=np.asarray(points,dtype=float)
    axis=np.gradient(p,axis=0)
    n=np.stack([axis[:,1],-axis[:,0]],axis=1)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
    offset=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offset[None,:,None]*n[:,None,:]
    fine=gaussian_filter(image,1.4)
    local=fine-gaussian_filter(image,8)
    # 暗縫相對周圍亮度低。因此 local 越負越好。
    cost=sample(local,q)+penalty*.08*(offset/radius)**2
    dp=cost.copy()
    trace=np.zeros(dp.shape,dtype=int)
    for i in range(1,len(p)):
        for j in range(len(offset)):
            lo,hi=max(0,j-2),min(len(offset),j+3)
            previous=dp[i-1,lo:hi]+.017*np.abs(np.arange(lo,hi)-j)
            k=lo+np.argmin(previous)
            trace[i,j]=k
            dp[i,j]+=previous[k-lo]
    route=[int(np.argmin(dp[-1]))]
    for i in range(len(p)-1,0,-1):
        route.append(trace[i,route[-1]])
    route=route[::-1]
    d=gaussian_filter1d(offset[route].astype(float),1.4)
    return p+d[:,None]*n,n

def seam_edges(image, path, normals, max_width, mode="gradient"):
    """從暗縫往兩側找亮暗轉折，得到兩條相對關節面。"""
    image=gaussian_filter(image,1.2)
    # 每一側獨立找梯度峰值，允許左右量測寬度不同。
    dist=np.arange(2,max_width+1)
    edges=[]
    for side in (-1,1):
        direction=normals*side
        q=path[:,None,:]+dist[None,:,None]*direction[:,None,:]
        delta=sample(image,q+direction[:,None,:])-sample(image,q-direction[:,None,:])
        # 微弱的距離代價，避免把鄰近強邊當成關節邊。
        if mode.startswith("rel"):
            # 量測暗縫到外側亮骨的相對亮度恢復，避免曝光差異。
            fraction=float(mode[3:])/100
            profile=sample(image,q)
            valley=sample(image,path)
            plateau=np.percentile(profile[:,-5:],70,axis=1)
            threshold=valley+fraction*np.maximum(plateau-valley,0)
            found=profile>=threshold[:,None]
            steps=dist[np.argmax(found,axis=1)].astype(float)
            steps[~np.any(found,axis=1)]=dist[-1]
        else:
            score=delta-(.00008 if mode=="weak" else .0006)*(dist-5)**2
            steps=dist[np.argmax(score,axis=1)].astype(float)
        steps=gaussian_filter1d(steps,1.4)
        edges.append(path+steps[:,None]*direction)
    return edges

def direct_joints(image, shapes, spec):
    """Task 2 直接找關節面；不假設重疊的分割邊等於關節面。"""
    radius,max_width,penalty=spec[:3]
    mode=spec[3] if len(spec)>3 else "gradient"
    c=shapes["Capitate"]
    center=c.mean(axis=0)
    # 依頭狀骨位置與大小推估兩組關節面搜尋帶。
    w=np.ptp(c[:,0]);h=np.ptp(c[:,1])
    t=np.linspace(0,1,44)
    c_s=np.column_stack([center[0]-w*.38 + w*.20*t**2,
                         center[1]+h*(-.04+.49*t)])
    c_l=np.column_stack([center[0]+w*(-.04+.43*t),
                         center[1]+h*(.46-.12*t**2)])
    # C–S 的縫偏直立；C–L 偏橫向。分別在兩條搜尋帶找暗縫。
    path,n=seam_path(image,c_s,radius,penalty)
    a,b=seam_edges(image,path,n,max_width,mode)
    # 根據關節面位置，靠頭狀骨的邊命名為 C1、C2。
    if np.linalg.norm(a.mean(0)-center)>np.linalg.norm(b.mean(0)-center):
        a,b=b,a
    path,n=seam_path(image,c_l,radius,penalty)
    d,e=seam_edges(image,path,n,max_width,spec[4] if len(spec)>4 else mode)
    if np.linalg.norm(d.mean(0)-center)>np.linalg.norm(e.mean(0)-center):
        d,e=e,d
    return {"C1":a,"S1":b,"C2":d,"L2":e}
