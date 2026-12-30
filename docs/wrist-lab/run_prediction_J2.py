"""DEMO：只保留 H8（分割）與 J2（關節面），不讀 GT。
執行：python run_prediction.py --images Public_20/images --output Student_Output
"""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

BONES = ("Capitate", "Scaphoid", "Lunate")
# 手工描述的通用骨形狀先驗；三個多邊形允許重疊。
SHAPES = {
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

# 01 讀取灰階影像，降低不同曝光的影響。
def load_gray(path):
    image=np.asarray(Image.open(path).convert("L"),dtype=float)
    if image.shape!=(650,650):
        raise ValueError("輸入應為老師指定的 650 × 650 影像")
    lo,hi=np.percentile(image,[1,99])
    return np.clip((image-lo)/max(hi-lo,1),0,1)

# 02 概略輪廓以弧長取樣，週期樣條連成閉合曲線。
def closed_curve(vertices,n=96):
    p=np.asarray(vertices,dtype=float)
    p=np.vstack([p,p[0]])
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.linspace(0,length[-1],n,endpoint=False)
    return CubicSpline(length,p,bc_type="periodic")(t)

# 03 旋轉切線取得骨頭向外法線。
def outward(p):
    tangent=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
    normal=np.stack([tangent[:,1],-tangent[:,0]],axis=1)
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-6)
    if np.mean(np.sum(normal*(p-p.mean(axis=0)),axis=1))<0:
        normal=-normal
    return normal

def sample(img,p):
    """雙線性插值，取得小數座標亮度。"""
    return map_coordinates(img,[p[...,1],p[...,0]],order=1,mode="nearest")

# 04 Task 1：每一點沿法線找骨邊與暗縫。
def refine_curve(image,p,radius,edge_weight,dark_weight,smooth):
    n=outward(p)
    offsets=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    g=gaussian_filter(image,1.4)
    inside=sample(g,q-4*n[:,None,:])
    outside=sample(g,q+4*n[:,None,:])
    middle=sample(g,q)
    score=edge_weight*(inside-outside)+dark_weight*(inside-middle)
    score-=.035*(offsets/radius)**2
    displacement=offsets[np.argmax(score,axis=1)].astype(float)
    displacement=gaussian_filter1d(displacement,smooth,mode="wrap")
    return p+displacement[:,None]*n

# 04b Task 1：以動態規劃讓輪廓點的位移連續。
def normal_dp(img,p,radius=28,smooth=2,regularizer=.035,step_penalty=.018,max_step=6):
    """沿輪廓法線看亮暗變化，動態規劃選出連續的骨邊。"""
    n=outward(p)
    offsets=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    g=gaussian_filter(img,1.4)
    inside=sample(g,q-4*n[:,None,:]); outside=sample(g,q+4*n[:,None,:])
    middle=sample(g,q)
    score=.45*(inside-outside)+1.15*(inside-middle)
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


# 05 Task 2：在關節搜尋帶中，以動態規劃找連續暗縫。
def seam_path(image,p):
    radius=36
    axis=np.gradient(p,axis=0)
    n=np.stack([axis[:,1],-axis[:,0]],axis=1)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
    offsets=np.arange(-radius,radius+1,2)
    q=p[:,None,:]+offsets[None,:,None]*n[:,None,:]
    fine=gaussian_filter(image,1.4)
    local=fine-gaussian_filter(image,8)
    # 較暗的像素代價較低；偏離搜尋帶與跳動均有代價。
    cost=sample(local,q)+.35*.08*(offsets/radius)**2
    dp=cost.copy()
    previous_index=np.zeros(dp.shape,dtype=int)
    for i in range(1,len(p)):
        for j in range(len(offsets)):
            lo,hi=max(0,j-2),min(len(offsets),j+3)
            prior_cost=dp[i-1,lo:hi]+.017*np.abs(np.arange(lo,hi)-j)
            k=lo+np.argmin(prior_cost)
            previous_index[i,j]=k
            dp[i,j]+=prior_cost[k-lo]
    # 從最後一列最低代價點回溯整條路徑。
    route=[int(np.argmin(dp[-1]))]
    for i in range(len(p)-1,0,-1):
        route.append(previous_index[i,route[-1]])
    d=gaussian_filter1d(offsets[route[::-1]].astype(float),1.4)
    return p+d[:,None]*n,n

# 06 暗縫兩側搜尋局部亮度門檻的位置。
def seam_edges(image,path,normals,fraction):
    g=gaussian_filter(image,1.2)
    distance=np.arange(2,17)
    edges=[]
    for side in (-1,1):
        direction=normals*side
        q=path[:,None,:]+distance[None,:,None]*direction[:,None,:]
        profile=sample(g,q)
        valley=sample(g,path)
        bright=np.percentile(profile[:,-5:],70,axis=1)
        threshold=valley+fraction*np.maximum(bright-valley,0)
        found=profile>=threshold[:,None]
        steps=distance[np.argmax(found,axis=1)].astype(float)
        steps[~np.any(found,axis=1)]=distance[-1]
        steps=gaussian_filter1d(steps,1.4)
        edges.append(path+steps[:,None]*direction)
    return edges

def detect_joints(image,capitate):
    center=capitate.mean(axis=0)
    w,h=np.ptp(capitate[:,0]),np.ptp(capitate[:,1])
    t=np.linspace(0,1,44)
    vertical=np.column_stack([center[0]-w*.38+w*.20*t**2,
                              center[1]+h*(-.04+.49*t)])
    horizontal=np.column_stack([center[0]+w*(-.04+.43*t),
                                center[1]+h*(.46-.12*t**2)])
    # 分別搜尋 C–S 與 C–L，靠頭狀骨的一側命名為 C1、C2。
    result={}
    for band,cname,oname,fraction in [(vertical,"C1","S1",.60),(horizontal,"C2","L2",.75)]:
        path,n=seam_path(image,band)
        a,b=seam_edges(image,path,n,fraction)
        if np.linalg.norm(a.mean(0)-center)>np.linalg.norm(b.mean(0)-center):
            a,b=b,a
        result[cname],result[oname]=a,b
    return result

# 07 依規定沿弧長每 0.5 px 重新取樣，計算雙向最近點。
def resample_curve(points):
    p=np.asarray(points,dtype=float)
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    keep=np.r_[True,np.diff(length)>1e-8]
    length,p=length[keep],p[keep]
    t=np.arange(0,length[-1]+1e-8,.5)
    return np.column_stack([np.interp(t,length,p[:,j]) for j in (0,1)])

def jsw(a,b):
    a,b=resample_curve(a),resample_curve(b)
    return float((cKDTree(b).query(a)[0].mean()+cKDTree(a).query(b)[0].mean())/2)

def predict_image(image):
    """原始影像 -> 三塊分割輪廓、四條關節面與兩個 JSW。"""
    shapes={b:closed_curve(SHAPES[b]) for b in BONES}
    # H8：三塊骨頭以連續找邊；月狀骨先以影像亮暗反差定位。
    masks={b:normal_dp(image,p) for b,p in shapes.items()}
    masks["Lunate"]=normal_dp(image,locate_bone(image,shapes["Lunate"]),radius=20)
    # J2：兩個關節使用 60%、75% 亮度門檻。
    capitate=refine_curve(image,shapes["Capitate"],12,.8,.45,4)
    joints=detect_joints(image,capitate)
    widths=[jsw(joints["C1"],joints["S1"]),jsw(joints["C2"],joints["L2"])]
    return masks,joints,widths

# 08 輸出老師 GUI 可讀的二值 .npy、JSW JSON 和疊圖。
def save_image(path,out):
    image=load_gray(path)
    masks,joints,widths=predict_image(image)
    for b,p in masks.items():
        target=out/b
        target.mkdir(parents=True,exist_ok=True)
        mask=Image.new("1",(650,650))
        ImageDraw.Draw(mask).polygon([tuple(x) for x in p],fill=1)
        np.save(target/(path.stem+".npy"),np.asarray(mask,dtype="uint8"))
    target=out/"JSW"/path.stem
    target.mkdir(parents=True,exist_ok=True)
    result={"unit":"pixel",
            "capitate_scaphoid":{"jsw":widths[0],"method":"Symmetric Mean Nearest-Point Distance"},
            "capitate_lunate":{"jsw":widths[1],"method":"Symmetric Mean Nearest-Point Distance"}}
    (target/"jsw_results.json").write_text(json.dumps(result,indent=2))
    (target/"joint_contours.json").write_text(json.dumps({k:p.tolist() for k,p in joints.items()},indent=2))
    base=Image.open(path).convert("RGB")
    draw=ImageDraw.Draw(base)
    colors={"C1":"#64e7ff","S1":"#ffe35e","C2":"#77f48f","L2":"#ff6bb6"}
    for name,p in joints.items():
        draw.line([tuple(x) for x in p],fill=colors[name],width=3)
        draw.text(tuple(p[len(p)//2]),name,fill=colors[name],stroke_width=1,stroke_fill="#000000")
    base.save(target/"jsw_overlay.png")
    print(f"{path.name}: C–S {widths[0]:.2f}px, C–L {widths[1]:.2f}px")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="650×650 手腕 X-ray：H8 分割、J2 JSW")
    parser.add_argument("--images",type=Path,required=True,help="單張影像或資料夾，不需要 GT")
    parser.add_argument("--output",type=Path,default=Path("Student_Output"))
    args=parser.parse_args()
    images=[args.images] if args.images.is_file() else [
        p for p in sorted(args.images.iterdir()) if p.suffix.lower() in (".bmp",".png",".jpg",".jpeg")]
    for path in images:
        save_image(path,args.output)
