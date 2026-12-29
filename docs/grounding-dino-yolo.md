# Grounding DINO 與 YOLO

## 要解決什麼問題？
同一張橋梁照片可能含有裂縫、鏽蝕與混凝土剝落。物件偵測需要同時知道劣化的類別與位置，而不是只替整張照片分類。

## 情境：辨識照片中的劣化

![文字提示、候選框與 YOLO 訓練的圖解](assets/grounding-dino-yolo-workflow.png)

1. 輸入照片。
2. 告訴 Grounding DINO 要找的對象，例如 `crack. rust. concrete spalling.`。
3. 模型對應文字與影像特徵，預測位置框（bounding box）、類別與分數。
使用預訓練模型時不需要自己先畫框，也不需要為每個新類別重新訓練。模型此前已透過大量影像與文字、區域標註學習對應關係。

## 比較

| 項目 | Grounding DINO | 傳統 YOLO |
|---|---|---|
| 任務 | 物件偵測 | 物件偵測 |
| 輸入 | 照片＋文字提示詞 | 照片 |
| 輸出 | 位置框、類別、分數 | 位置框、類別、分數 |
| 使用預訓練模型 | 不需自行標註 | 不需自行標註 |
| 新增類別 | 可直接修改提示詞 | 通常須標註和微調 |
| 推論速度 | 通常較慢 | 通常較快 |
| 用途 | 探索、輔助標註 | 固定類別的大量偵測 |

YOLO-World 也能用文字指定類別，這裡比較的是傳統固定類別的 YOLO。速度取決於模型大小、硬體與設定。

## 與橋梁檢測的關係
1. Grounding DINO 先找可能的劣化並產生候選框。
2. 人工修正漏標、誤標與位置。
3. 用確認後的標註訓練 YOLO。
4. 用獨立測試集檢核效果，再以 YOLO 大量偵測。
如果要取得精確的裂縫輪廓，而非方框，可進一步評估影像分割模型（例如 SAM）。細微裂縫不能只靠候選框判斷。

## 來源
- [Grounding DINO 原始論文](https://arxiv.org/abs/2303.05499)
- [Grounding DINO 官方實作](https://github.com/IDEA-Research/GroundingDINO)
- [YOLO 標註格式](https://docs.ultralytics.com/datasets/detect)
- [YOLO-World](https://docs.ultralytics.com/models/yolo-world)
