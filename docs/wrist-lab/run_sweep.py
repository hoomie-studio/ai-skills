"""先粗網格，再縮小範圍。每種參數讀取同一批原圖，預測完成才讀老師標註。"""
from pathlib import Path
import sys
import cv2
import numpy as np
import csv,json,itertools
from parameter_methods import predict,distance,bones,pairs,faces
root=Path(sys.argv[1]) # 執行：python run_sweep.py Public_20
images=[cv2.imread(str(root/'images'/f'{i}.bmp'),0) for i in range(20)]
# 參考資料只用於預測後的評分。 
ref=list(csv.DictReader(open(root/'reference_jsw.csv',encoding='utf-8-sig')))
print('CSV keys',ref[0].keys(),flush=True)
print('Annotations',list((root/'annotations').iterdir())[:3],flush=True)
refs={int(r['image_id']):np.array([float(r['capitate_scaphoid_jsw_px']),float(r['capitate_lunate_jsw_px'])]) for r in ref}
sweep=json.load(open("sweep.json"))["sweep"] if Path("sweep.json").exists() else {}
def evaluate(b,w,g,c):
    k=f'{b:.2f}/{w:.1f}/{g:.1f}/{c:.1f}'
    if k in sweep:return k
    rows=[]
    for i,img in enumerate(images):
        masks,curves,center,radius=predict(img,3,b,w,g,c)
        # 標註不參與上述預測，只在這裡讀取計算評分。
        dice=[]
        for bone,mask in zip(bones,masks):
            gt=np.load(root/'GT'/bone/f'{i}.npy')>0
            p=mask>0;dice.append(2*(p&gt).sum()/(p.sum()+gt.sum()))
        truth={s['label']:np.array(s['points']) for s in json.load(open(root/'annotations'/f'{i}.json'))['shapes']}
        widths=np.array([distance(curves[0],curves[1]),distance(curves[2],curves[3])])
        loc=[distance(p,truth[f]) for p,f in zip(curves,faces)]
        rows.append([*dice,*np.abs(widths-refs[i]),*loc])
    a=np.asarray(rows)
    sweep[k]={'parameters':[b,w,g,c],'rows':rows}
    print(k,'seg',round(a[:,:3].mean(),4),'joint',round(a[:,3:5].mean(),4),'location',round(a[:,5:].mean(),3),flush=True)
    return k
def seg_score(k):return np.array(sweep[k]['rows'])[:,:3].mean()
def joint_score(k):return np.array(sweep[k]['rows'])[:,3:5].mean()
# 粗網格：五段最弱弧權重 0.4、0.8、1.2；骨邊位移懲罰距離 8、12、16。
seg_coarse=[evaluate(b,w,3,10) for b,w in itertools.product((.4,.8,1.2),(8,12,16))]
best=max(seg_coarse,key=seg_score)
b,w,_,_=sweep[best]['parameters']
# 細網格：縮小為權重 ±0.2、位移尺度 ±2 像素。
seg_fine=[evaluate(round(max(.1,b+db),2),w+dw,3,10) for db,dw in itertools.product((-.2,0,.2),(-2,0,2))]
seg_keys=sorted(set(seg_coarse+seg_fine))
best_seg=max(seg_keys,key=seg_score)
# 關節獨立掃描：保持原定位與骨邊參數，改預期間距和圓心距離約束。
joint_coarse=[evaluate(.8,12,g,c) for g,c in itertools.product((2,3,4),(8,10,12))]
best=min(joint_coarse,key=joint_score)
_,_,g,c=sweep[best]['parameters']
joint_fine=[evaluate(.8,12,max(.5,g+dg),c+dc) for dg,dc in itertools.product((-.5,0,.5),(-1,0,1))]
joint_keys=sorted(set(joint_coarse+joint_fine))
best_joint=min(joint_keys,key=joint_score)
# 細網格最佳落在邊界，再向低權重／低間距懲罰、小幅增大尺度檢查一次。
# 本次預先限制最外範圍；若仍在邊界，就只稱區間內最佳，不宣稱數學收斂。
seg_check=[evaluate(b,w,3,10) for b,w in itertools.product((0,.1,.2),(18,20,22))]
seg_keys=sorted(set(seg_keys+seg_check));best_seg=max(seg_keys,key=seg_score)
joint_check=[evaluate(.8,12,g,c) for g,c in itertools.product((1,1.5),(13,14,15))]
joint_keys=sorted(set(joint_keys+joint_check));best_joint=min(joint_keys,key=joint_score)
# 另驗證把兩題各自最佳參數合併時是否互相影響。
b,w,_,_=sweep[best_seg]['parameters'];_,_,g,c=sweep[best_joint]['parameters']
combined=evaluate(b,w,g,c)
# 每組外部四張保留作評分；其餘十六張選參數，不使用那四張標註挑參數。
def cv(keys,which):
    a=np.array([sweep[k]['rows'] for k in keys])
    test=np.array(list(itertools.combinations(range(20),4)))
    held=a[:,test].mean(axis=2)
    develop=(a.sum(axis=1)[:,None]-4*held)/16
    metric=develop[:,:,:3].mean(2) if which=='seg' else develop[:,:,3:5].mean(2)
    pick=metric.argmax(0) if which=='seg' else metric.argmin(0)
    chosen=held[pick,np.arange(len(test))]
    from collections import Counter
    stats={'choices':dict(Counter(keys[i] for i in pick)),'mean':chosen.mean(0).tolist(),'sd':chosen.std(0).tolist(),'worst':chosen.min(0).tolist(),'maximum':chosen.max(0).tolist()}
    with open(which+'-splits.csv','w') as f:
        writer=csv.writer(f);writer.writerow(['image1','image2','image3','image4','selected','DiceC','DiceS','DiceL','AECS','AECL','C1','S1','C2','L2'])
        writer.writerows([[*t,keys[p],*v] for t,p,v in zip(test,pick,chosen)])
    return stats
out={'sweep':sweep,'coarse_seg':seg_coarse,'fine_seg':seg_fine,'coarse_joint':joint_coarse,'fine_joint':joint_fine,'check_seg':seg_check,'check_joint':joint_check,'combined':combined,'best_seg':best_seg,'best_joint':best_joint,'cv_seg':cv(seg_keys,'seg'),'cv_joint':cv(joint_keys,'joint')}
json.dump(out,open('sweep.json','w'))
print('BEST',best_seg,seg_score(best_seg),best_joint,joint_score(best_joint))
print('CV',out['cv_seg'],out['cv_joint'])
