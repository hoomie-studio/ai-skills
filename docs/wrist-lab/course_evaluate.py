from pathlib import Path
import sys
import cv2
import numpy as np
import itertools,csv,json
from course_methods import predict,BONES
root=Path(sys.argv[1]) # 執行：python course_evaluate.py Public_20
names=['sobel','canny','otsu']
results={}
for name in names:
    records=[]
    for i in range(20):
        img=cv2.imread(str(root/'images'/f'{i}.bmp'),0)
        masks=predict(img,name)
        scores=[]
        for b in BONES:
            pred=masks[b]>0
            out=Path(name)/b;out.mkdir(parents=True,exist_ok=True)
            np.save(out/f'{i}.npy',pred.astype('uint8'))
            label=np.load(root/'GT'/b/f'{i}.npy')>0
            scores.append(2*np.count_nonzero(pred&label)/(np.count_nonzero(pred)+np.count_nonzero(label)))
        records.append(scores)
    results[name]=records
    print(name,np.mean(records,axis=0),np.mean(records),flush=True)
a=np.array([results[n] for n in names])
all_idx=set(range(20)); splits=[]
for test in itertools.combinations(range(20),4):
    dev=sorted(all_idx-set(test))
    pick=a[:,dev,:].mean(axis=(1,2)).argmax()
    scores=a[pick,list(test),:].mean(0)
    splits.append([*test,names[pick],*scores])
with open('splits.csv','w') as f:
    w=csv.writer(f);w.writerow(['test1','test2','test3','test4','selected',*BONES]);w.writerows(splits)
with open('scores.json','w') as f:json.dump(results,f)
print('Cross-validation',np.mean([s[5:] for s in splits],0),np.std([s[5:] for s in splits],0),np.min([s[5:] for s in splits],0))
from collections import Counter
print(Counter(s[4] for s in splits))
