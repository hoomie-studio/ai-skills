"""影像與標註分離：先輸出預測，再讀 GT 計算指標。"""
from pathlib import Path
from itertools import combinations
from PIL import Image, ImageDraw
import numpy as np
import csv, json, io, base64, argparse
from wrist_methods import *

DATA=Path('Public_20')

def dice(a,b):
    return float(2*np.count_nonzero(a & b)/(np.count_nonzero(a)+np.count_nonzero(b)))

def file_image(path):
    buffer=io.BytesIO()
    Image.open(path).convert("L").save(buffer,format="PNG",optimize=True)
    return "data:image/png;base64,"+base64.b64encode(buffer.getvalue()).decode()

def points_json(p):
    return np.round(p,2).tolist()

def evaluate(data,out):
    out.mkdir(exist_ok=True,parents=True)
    references={}
    with open(data/"reference_jsw.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            references[int(r["image_id"])]=[float(r["capitate_scaphoid_jsw_px"]),float(r["capitate_lunate_jsw_px"])]
    result={"imageIds":list(range(20)),"methods":METHODS,"images":{},"results":{}}
    for i in range(20):
        image=load_gray(data/"images"/f"{i}.bmp")
        shapes0={b:closed_curve(SHAPES[b]) for b in BONES}
        pose=align_pose(image,shapes0)
        tight=align_pose(image,{b:closed_curve(SHAPES_WIDE[b]) for b in BONES},tight=True)
        # 先預測全部方法，再開啟 GT。
        all_predictions={key:predict(image,key,tight if METHODS[key]["pose"]=="tight" else pose)
                         for key in METHODS}
        all_joints={key:(direct_joints(image,shapes,METHODS[key]["seam"]) if "seam" in METHODS[key]
                          else joint_contours(shapes))
                    for key,shapes in all_predictions.items()}
        # 評估階段：才開啟老師提供的標註。
        gt={b:np.load(data/"GT"/b/f"{i}.npy").astype(bool) for b in BONES}
        annotations=json.loads((data/"annotations"/f"{i}.json").read_text())
        gt_contours={r["label"]:r["points"] for r in annotations["shapes"] if r["label"] in ("C1","S1","C2","L2")}
        gt_masks={}
        for b in BONES:
            # 私人資料包中保留原始 GT 的輪廓邊界（由遮罩提取）。
            from scipy.ndimage import binary_erosion
            y,x=np.where(gt[b] & ~binary_erosion(gt[b]))
            gt_masks[b]=np.column_stack([x,y]).tolist()
        result["images"][str(i)]={"source":file_image(data/"images"/f"{i}.bmp"),"reference":references[i],"gtContours":gt_contours,"gtBoundary":gt_masks}
        for key,shapes in all_predictions.items():
            metrics=[dice(mask_from_curve(shapes[b],image.shape),gt[b]) for b in BONES]
            joints=all_joints[key]
            widths=[jsw(joints["C1"],joints["S1"]),jsw(joints["C2"],joints["L2"])]
            errors=np.abs(np.asarray(widths)-references[i])
            # 輪廓定位的附加檢查：避免只追求 JSW 數值接近。
            # 以對應 GT 關節面與預測的雙向最近距離衡量位置偏差。
            location=[jsw(joints[label],gt_contours[label]) for label in ("C1","S1","C2","L2")]
            result["results"].setdefault(key,{})[str(i)]={
                "dice":metrics,"jsw":widths,"ae":errors.tolist(),"location":location,
                "polygons":{b:points_json(shapes[b]) for b in BONES},
                "contours":{b:points_json(joints[b]) for b in joints}}
        print("完成",i, "位置",np.round(pose,2),flush=True)
    # 每個版本以完全相同的 20 張影像評估。
    scores={k:np.array([result["results"][k][str(i)]["dice"] for i in range(20)]) for k in METHODS}
    errors={k:np.array([result["results"][k][str(i)]["ae"] for i in range(20)]) for k in METHODS}
    location={k:np.array([result["results"][k][str(i)]["location"] for i in range(20)]) for k in METHODS}
    ref=np.array([references[i] for i in range(20)])
    summary={k:{"dice":scores[k].mean(0).tolist(),"diceMean":float(scores[k].mean()),"mae":errors[k].mean(0).tolist(),"maeMean":float(errors[k].mean()),"location":location[k].mean(0).tolist(),"locationMean":float(location[k].mean()),"relativeError":(errors[k]/ref).mean(0).tolist()} for k in METHODS}
    # 20 任取 4 = 4,845 種外層測試組合。
    # 每個外層只以其餘 16 張做候選方法選擇；選完才取測試分數。
    # 固定候選之預測不因折數重算，因為預測沒有學習或讀 GT。
    pairs=list(combinations(range(20),4))
    trials=[]
    allmethods=list(METHODS)
    for test in pairs:
        dev=sorted(set(range(20))-set(test)); t=list(test)
        best_d=max(allmethods,key=lambda k:scores[k][dev].mean())
        best_j=min(allmethods,key=lambda k:errors[k][dev].mean())
        trials.append({"test":t,"dev":dev,"task1":best_d,"task2":best_j,
                       "dice":scores[best_d][t].mean(0).tolist(),"mae":errors[best_j][t].mean(0).tolist(),
                       "location":location[best_j][t].mean(0).tolist()})
    def stats(key):
        values=np.array([t[key] for t in trials])
        return {"mean":values.mean(0).tolist(),"std":values.std(0).tolist(),
                "min":values.min(0).tolist(),"max":values.max(0).tolist()}
    cv={"count":len(trials),"dice":stats("dice"),"mae":stats("mae"),"location":stats("location"),
        "task1Selections":{k:sum(t["task1"]==k for t in trials) for k in METHODS},
        "task2Selections":{k:sum(t["task2"]==k for t in trials) for k in METHODS}}
    # Fivefold 可重播示例：seed 固定，4 張一組；方法選擇與測試相互隔離。
    rng=np.random.default_rng(42);folds=rng.permutation(20).reshape(5,4)
    trial_lookup={tuple(t["test"]):t for t in trials}
    cv["fivefold"]=[trial_lookup[tuple(sorted(fold))] for fold in folds]
    result["summary"]=summary;result["cv"]=cv;result["splits"]=trials
    (out/"wrist-private.json").write_text(json.dumps(result,separators=(",",":")))
    (out/"wrist-public.json").write_text(json.dumps({"methods":METHODS,"summary":summary,"cv":cv},ensure_ascii=False,indent=2))
    with (out/"all_4845_folds.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["test_images","development_images","Task1_method","Task2_method","Dice_C","Dice_S","Dice_L","MAE_CS","MAE_CL"])
        for t in trials:w.writerow([",".join(map(str,t["test"])),",".join(map(str,t["dev"])),t["task1"],t["task2"],*t["dice"],*t["mae"]])
    print(json.dumps({"summary":summary,"cv":cv},ensure_ascii=False,indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,default=DATA)
    parser.add_argument("--out",type=Path,default=Path("results"))
    args=parser.parse_args()
    evaluate(args.data,args.out)
