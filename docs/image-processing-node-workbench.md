# 影像處理節點式實驗平台｜ComfyUI 介面參考與 Agent 實作提示詞

## 介面參考

![ComfyUI 官方工作流介面](assets/study-56-comfy-reference.jpg)

來源：[ComfyUI 官方工作流程說明](https://docs.comfy.org/basic-concepts/workflow)。參考的是節點、連線、參數和工作流儲存的操作方式，實際介面採用原有私人行事曆的簡潔版型：黑白灰、清楚邊界、簡短標籤、大圖片格、少量功能性圖像。不要直接複製 ComfyUI 的密集介面。

我建議以 React Flow（@xyflow/react）做前端，Python FastAPI、OpenCV、NumPy 做後端。使用者能直接拖拉節點、接線、調參數。AI Agent 則讀寫同一份可執行的 workflow JSON。這種做法適合以傳統影像處理為主的研究，不需要為每個節點裝生成模型。

參考：[React Flow 自訂節點](https://reactflow.dev/learn/customization/custom-nodes) · [連線驗證](https://reactflow.dev/examples/interaction/validation) · [ComfyUI 節點](https://docs.comfy.org/basic-concepts/nodes) · [ComfyUI 原始碼](https://github.com/Comfy-Org/ComfyUI)

## 介面示意圖

![影像處理節點平台介面示意](assets/study-56-interface-mockup.jpg)

左欄拖放節點、上方串接流程、右欄調整選定節點的參數；下方固定五欄四列共二十張結果。這是生成的視覺概念，影像及輪廓為合成示意，不是實際處理結果。Agent 應以此版面和下面的功能規格為準。

## 交給本地 AI Agent 的實作提示詞

> **任務**：建立一個供研究與實驗使用的本機影像處理節點平台。先讀既有專案與需求、展示介面 wireframe 及資料流供我確認，確認後再實作。參考 ComfyUI 的拖拉、端口連線、節點預覽、工作流存取，不照抄整體 UI。視覺沿用既有行事曆：簡單黑白灰、清楚細線、大格子、無漸層、無陰影、無裝飾性文字，使用繁體中文與台灣黑體。
>
> **介面**：左側可搜尋或依功能分類的節點列表。從列表拖入上方節點畫布，從輸出端口拖線至相容輸入端口，支援重排、刪除、框選、縮放、Undo/Redo、分支、合併，點選節點才展開參數，能控制或鎖住上游參數。畫面下半部是 20 張固定順序的結果總覽，桌機優先 5 欄×4 列（也可切換 4 欄×5 列），依視窗比例調整。窄螢幕自適應，可用拖曳分隔線調整上下高度。每格保留明顯的原圖縮圖／處理結果，選中可同步切換原圖、中間節點輸出、最終遮罩、輪廓疊圖或參考標註。不要用分頁來隱藏桌機的 20 筆結果；允許放大單張但保留返回整批。
>
> **節點庫**：載入影像、灰階、亮度／對比、Gaussian、Median、Bilateral、Sobel、Canny、Threshold／Otsu、Adaptive Threshold、Morphology、Connected Components、Mask / Overlay、Histogram、Measure、Save Results；先完成最小必要節點，再以 registry 方式擴增。灰階、RGB、浮點梯度和二值 mask 使用明確資料型別與 metadata，禁止不相容的端口連接。每個節點包含參數介面、常用預設值、單位及演算法版本；不硬編號針對特定照片特調。
>
> **批次執行**：每次點擊執行或調完參數（debounce 約 300–500 ms，可關閉即時）時，給同一份 immutable workflow revision 及 20 個 job ID。所有影像用完全相同的參數跑完，顯示進度 0/20 至 20/20。可以逐張顯示本輪結果，但不可混用前後兩次的版本；比較只採用已完成的同版本批次。點某節點可選「全批次顯示此節點輸出」。單節點修改只讓受影響的下游快取失效；快取 key 含輸入雜湊、上游版本、參數、節點實作版本；支援取消舊批次與錯誤重跑，不覆蓋原始資料。所有處理先保證正確性，再優化並行速度。
>
> **Agent 介面**：workflow.json 為唯一可執行資料格式，節點 id、type、params、input/output ports、edges、schema version 與畫布座標分開。Agent 可透過 API 取得節點規格、讀取目前圖、建立候選 JSON、調整參數、呼叫 batch run、取得每張結果、metrics.json 和失敗日誌。每次候選建立版本，不修改目前使用者保留的基線。禁止讓 Agent 在 API 傳入任意 Python 指令。只接受已登錄節點與經 schema 驗證的參數。
>
> **後端**：FastAPI 提供 GET /nodes、POST /workflows/validate、POST /runs、GET /runs/{id}、GET /runs/{id}/results、DELETE /runs/{id}（取消）；使用 WebSocket 或 SSE 回報批次進度。工作流先檢查 DAG 循環、缺少輸入、資料型態、參數範圍，再拓撲排序執行；影像以 repository ID 引用，不在前端 JSON 裡塞入編碼圖檔。用穩定的檔名和 manifest 保存結果、每個節點輸出、版本、時間，匯出完整 ZIP（workflow.json、參數、結果與報表）。
>
> **研究驗收**：現有資料若有正確標註 GT，只能透過獨立 evaluate 節點在預測完成後評估，不能把 GT 接到 prediction 的處理節點、不能以圖號特調。結果顯示 Dice/IoU（若有 mask GT）、邊界距離或其他指定指標；沒有 GT 時不顯示捏造數值。研究允許的演算法以老師或研究規範為優先。系統採本機資料；禁止把原圖、標註與私人研究資料公開或傳至未經授權的第三方。
>
> **最低驗收條件**：A. 可拖拉節點、連線、調參數與匯入／匯出 JSON。B. 原圖與同節點處理結果可在 20 筆畫面同步查看。C. 變更單一參數後，全批次顯示同一 revision，舊批次不得污染新批次。D. 不相容接線與循環會提示錯誤；節點失敗可定位。E. 同一張影像、工作流版本、參數，重新執行得到相同結果（對確定性方法）。F. 至少比較兩種方法在同批 20 張上的結果；真實執行測試、提供桌機畫面截圖和自我驗收表。不要在驗收前宣告完成。先完成拖放、參數及批次同步，再加進階 Agent 自動最佳化。

## 最小資料結構示例

下面是可讓 Agent 產生的自訂工作流格式示意（並非 ComfyUI 官方 JSON 格式），實際欄位需由前後端一起定義。每筆輸入圖片由批次引擎分配。

```json
{
  "schemaVersion": 1,
  "revision": "v001",
  "nodes": [
    {"id":"input","type":"ImageInput","params":{},"position":{"x":0,"y":0}},
    {"id":"gray","type":"Grayscale","params":{},"position":{"x":230,"y":0}},
    {"id":"blur","type":"GaussianBlur","params":{"kernel":5,"sigma":1.2},"position":{"x":460,"y":0}},
    {"id":"edge","type":"Canny","params":{"low":40,"high":100},"position":{"x":690,"y":0}},
    {"id":"view","type":"Preview","params":{},"position":{"x":920,"y":0}}
  ],
  "edges": [
    {"source":"input","sourcePort":"image","target":"gray","targetPort":"image"},
    {"source":"gray","sourcePort":"gray","target":"blur","targetPort":"gray"},
    {"source":"blur","sourcePort":"gray","target":"edge","targetPort":"gray"},
    {"source":"edge","sourcePort":"edges","target":"view","targetPort":"image"}
  ],
  "batch": {"imageIds": ["img01","img02","img03"],"selectedPreviewNode":"edge"}
}
```

示例只列出三個 ID 保持格式清楚。實際批次為 20 張；不可將示例數據當作已處理的結果。以上為需求與技術方案，尚未開發或驗收真實介面。
