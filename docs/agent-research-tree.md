# AI 自主研究：用實驗樹呈現模型訓練進度

[AIDE](https://github.com/wecoai/aideml) · [AI Scientist-v2](https://arxiv.org/html/2504.08066v1)

![AI Scientist-v2 四階段的實驗樹](https://arxiv.org/html/2504.08066v1/experiment_tree_v2.png)

Yamada 等人（2025），AI Scientist-v2 圖 2（CC BY 4.0）。

影像辨識模型的訓練往往需要反覆測試。例如橋梁劣化分割，研究者會試不同損失函數、輸入解析度和資料增強方式。DEMO 的概念是將這些嘗試交給 AI 執行；模型指標放在遊戲式主畫面，實驗樹顯示每個新方法從哪一個版本延伸。有效的方法成為主幹，效果不佳的分支仍可回顧。

這個構想和 AIDE（2025）的 agentic tree search 很接近：AI 每次提出或修改一份訓練程式，執行後取得評估指標，再從表現較好的節點繼續探索，失敗的節點可以除錯或停止。AI Scientist-v2 也把搜尋文獻、建立基準、調參、主要實驗與消融分析連成一套流程，保留不同實驗版本，完成後以多次重跑確認結果。這些是相關公開研究，並非原 DEMO 已確認使用的框架。

## 如何讓研究進度可以被看見？

| 視覺元素 | 代表資訊 |
|---|---|
| 樹根 | 固定資料集、資料分割、Baseline |
| 枝幹 | 試驗方法、參數、文獻依據 |
| 葉片 | 實驗編號、mIoU、成本、成功／失敗 |
| 主幹 | 通過評估、可重現的最佳版本 |
| 儀表板 | 目前執行、排行榜、訓練進度 |

## 我的學習心得

我最想學的是讓實驗樹同時成為研究日誌。假設要改善橋梁裂縫辨識，Agent 可以先讀文獻，再提出 Dice Loss、Focal Loss 或不同解析度的實驗分支；每次只調整可歸因的變數，記下為什麼要試、訓練設定、Git 版本、結果與失敗原因。點擊葉片時，要能看到原始依據、學習曲線及預測遮罩。

mIoU 是各類別交集與聯集比值的平均，分數提高不一定表示少數劣化類別也改善。模型應在固定且按橋梁或拍攝期別隔離的訓練／驗證資料下比較，並用獨立測試集做最終評估；將 per-class IoU、混淆矩陣和執行時間一起留存。對有提升的節點，使用不同隨機種子重跑並做消融實驗。AI 可在預先設定的算力和時間內自主探索，人保留研究目標、測試標準以及正式結論的決策。

## 延伸閱讀

- [AIDE 論文](https://arxiv.org/abs/2502.13138)
- [AIDE 開源專案與樹狀視覺化](https://github.com/wecoai/aideml)
- [AI Scientist-v2 論文](https://arxiv.org/html/2504.08066v1)
- [MLflow：Optuna 與父子實驗紀錄](https://mlflow.org/docs/latest/ml/getting-started/hyperparameter-tuning)
- [autoresearch：固定預算的自主實驗迴圈](https://github.com/karpathy/autoresearch)
