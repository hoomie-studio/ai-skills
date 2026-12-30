"""重用已驗證候選的分數，比較全網格與固定種子少量隨機＋鄰近搜尋。"""
import numpy as np,json,itertools,time
from pathlib import Path
s=json.load(open('sweep.json'))
tests=np.array(list(itertools.combinations(range(20),4)))
def evaluate(keys,kind):
 a=np.array([s['sweep'][k]['rows'] for k in keys])
 held=a[:,tests].mean(axis=2)
 dev=(a.sum(axis=1)[:,None]-4*held)/16
 objective=dev[:,:,:3].mean(2) if kind=='seg' else -dev[:,:,3:5].mean(2)
 # 量測選參本身的運算時間（所有影像預測事先已快取）。
 start=time.perf_counter(); picks=objective.argmax(0);full_elapsed=time.perf_counter()-start
 full=held[picks,np.arange(len(tests))]
 params=np.array([s['sweep'][k]['parameters'] for k in keys])
 cols=[0,1] if kind=='seg' else [2,3]
 p=params[:,cols]
 scale=np.ptp(p,axis=0);scale[scale==0]=1
 distances=np.linalg.norm((p[:,None,:]-p[None,:,:])/scale,axis=2)
 baseline=keys.index('0.80/12.0/3.0/10.0')
 rng=np.random.default_rng(42)
 init=[baseline]+[int(x) for x in rng.choice([i for i in range(len(keys)) if i!=baseline],min(7,len(keys)-1),replace=False)]
 out=[];n_evals=[];trajectory=[]
 start=time.perf_counter()
 for j in range(len(tests)):
    chosen=list(init)
    best=max(chosen,key=lambda k:objective[k,j]);path=[float(objective[best,j])]
    for _ in range(2):
        near=[int(i) for i in np.argsort(distances[best]) if i not in chosen][:4]
        chosen.extend(near)
        best=max(chosen,key=lambda k:objective[k,j]);path.append(float(objective[best,j]))
    out.append(held[best,j]);n_evals.append(len(chosen));trajectory.append(path)
 elapsed=time.perf_counter()-start;a=np.array(out)
 metrics=slice(0,3) if kind=='seg' else slice(3,5)
 return {'kind':kind,'candidate_count':len(keys),'full_mean':full[:,metrics].mean(0).tolist(),'full_sd':full[:,metrics].std(0).tolist(),'full_worst':(full[:,metrics].min(0) if kind=='seg' else full[:,metrics].max(0)).tolist(),'full_selection_sec':full_elapsed,'quick_mean':a[:,metrics].mean(0).tolist(),'quick_sd':a[:,metrics].std(0).tolist(),'quick_worst':(a[:,metrics].min(0) if kind=='seg' else a[:,metrics].max(0)).tolist(),'quick_evals':float(np.mean(n_evals)),'quick_selection_sec':elapsed,'seed':42,'stage_objective_mean':np.mean(trajectory,0).tolist()}
sk=sorted(set(s['coarse_seg']+s['fine_seg']+s['check_seg']))
jk=sorted(set(s['coarse_joint']+s['fine_joint']+s['check_joint']))
r=[evaluate(sk,'seg'),evaluate(jk,'joint')]
json.dump(r,open('quick-search.json','w'))
for v in r:print(v)
