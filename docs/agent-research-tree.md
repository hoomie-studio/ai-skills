# AI 自主研究：用實驗樹呈現模型訓練進度

[AIDE](https://github.com/wecoai/aideml) · [AI Scientist-v2](https://arxiv.org/html/2504.08066v1)

![實驗分數應重跑並採獨立測試](assets/study-28-dialogue-v4.png)

![基準模型分支實驗及重跑驗證](assets/study-28-technical-v4.png)

訓練橋梁裂縫辨識模型，第一版可能漏掉細裂縫。研究者往往得讀文獻，再試不同解析度、損失函數和參數。將這些嘗試畫成實驗樹，從基準模型開始，每次改動就長出一個新分支。表現好的分支可以繼續測試，失敗的分支則留下紀錄。

AIDE（2025）讓 Agent 提出訓練程式、執行並讀取評估結果，再從較好的節點繼續探索。AI Scientist-v2 把閱讀文獻、建立基準、調整參數與驗證方法連成一套實驗流程。這兩個公開研究與 DEMO 概念接近，DEMO 實際使用哪個框架尚未確認。

## 如何閱讀論文裡的實驗樹？

原論文圖由左到右展示四個階段：先建立基準模型、測試參數、探索新的研究方向、最後做消融分析（移除某個改進，檢查它是否真的有用）。每個節點代表一份可執行的實驗，而非一篇文章或一個任務。

![AI Scientist-v2 四階段的實驗樹，依成功、失敗、調參、消融、重複試驗及彙整分類](https://arxiv.org/html/2504.08066v1/experiment_tree_v2.png)

Yamada 等人（2025），AI Scientist-v2 圖 2（CC BY 4.0）。各階段從最佳實驗節點延伸，並保留失敗、重複試驗與匯總節點。

| 視覺元素 | 代表資訊 |
| --- | --- |
| 樹根 | 固定資料集、資料分割、Baseline |
| 枝幹 | 試驗方法、參數、文獻依據 |
| 葉片 | 實驗編號、mIoU、成本、成功／失敗 |
| 主幹 | 通過評估、可重現的最佳版本 |
| 儀表板 | 目前執行、排行榜、訓練進度 |

## 學習心得

圖卡用 Focal Loss 分支示範可能的改進，並非實測結果。例如固定同一份驗證影像，讓 Agent 先試 Dice Loss，再試 Focal Loss，比較裂縫分割的 mIoU。IoU 表示預測的裂縫範圍與人工標註重疊的程度；mIoU 是各類別 IoU 的平均。較高分的分支用不同隨機種子重跑，最終再用未參與調整的測試集檢驗。

每個節點應能查到文獻依據、訓練設定、程式版本、預測遮罩、各類別 IoU、混淆矩陣、執行時間及失敗原因。訓練及驗證資料應依橋梁或拍攝期別分開；最後用獨立測試集檢驗，再由研究者決定正式結論。

## 延伸閱讀

- [AIDE 論文](https://arxiv.org/abs/2502.13138)
- [AIDE 開源專案與樹狀視覺化](https://github.com/wecoai/aideml)
- [AI Scientist-v2 論文](https://arxiv.org/html/2504.08066v1)
- [MLflow：Optuna 與父子實驗紀錄](https://mlflow.org/docs/latest/ml/getting-started/hyperparameter-tuning)
- [autoresearch：固定預算的自主實驗迴圈](https://github.com/karpathy/autoresearch)
