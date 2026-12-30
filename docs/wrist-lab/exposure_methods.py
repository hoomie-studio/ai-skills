"""只更改原始灰階預處理；後續使用固定的五段圓弧預測器。"""
import numpy as np,cv2
def stretch(gray,lo,hi,target_low=0,target_high=255):
    return np.clip(target_low+(gray.astype(float)-lo)*(target_high-target_low)/max(hi-lo,1),0,255).astype('uint8')
def preprocess(gray,method):
    # 固定腕骨分析窗與原始直方圖一致，無老師標註。
    roi=gray[200:510,160:490]
    if method=='whole':
        lo,hi=np.percentile(gray,[2,98])
        return stretch(gray,lo,hi)
    if method=='roi':
        lo,hi=np.percentile(roi,[5,95])
        return stretch(gray,lo,hi,70,220)
    if method=='clahe':
        return cv2.createCLAHE(clipLimit=2.0,tileGridSize=(8,8)).apply(gray)
    # 只對低亮度或顯著窄的原始直方圖做固定ROI拉伸，其餘保持原值。
    lo,hi=np.percentile(roi,[5,95])
    if hi<160 or hi-lo<65:
        return stretch(gray,lo,hi,70,220)
    return gray
