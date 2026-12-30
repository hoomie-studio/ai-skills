"""外層四張不參與選參；對16張開發集計算固定平均＋波動分數。"""
import numpy as np

def choose_stable(development_scores, task, penalty=0.25):
    # 輸入形狀：候選方法 × 16 張影像 × 指標數。
    per_image = np.asarray(development_scores).mean(axis=2)
    mean = per_image.mean(axis=1)
    deviation = per_image.std(axis=1)
    # 分割越大越好；關節誤差越小越好。
    objective = mean - penalty * deviation if task == "seg" else -mean - penalty * deviation
    return int(np.argmax(objective))
