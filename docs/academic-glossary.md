# 學術詞彙

## 收錄方式
- 列表：英文名稱、中文名稱、短定義；可搜尋、依領域分類。
- 詞彙內容：一句定義、情境與問題、運作原理（技術圖解）、相關方法比較、使用情境、常見問題（每詞三題）、來源與相關詞彙。
- 延用現有灰白網頁風格。圖解依共用生圖規範；不加入執行回報、產品推廣或多餘說明。
- 架構參考：[Meshy 攝影測量詞彙頁](https://www.meshy.ai/zh-Hant/3d-glossary/photogrammetry)。

## Ray Casting（射線投射）
沿指定方向發出射線，計算與三維物件的交點。例：橋梁照片上的裂縫像素，透過已知相機內外方位轉成世界座標射線，再與已對齊的三角網格求交。射線 P(t)=O+tD，t≥0。O 是起點、D 為方向；D 為單位向量時 t 是距離。最近有效交點為可見表面候選，需檢查遮擋、相機參數、座標對齊及模型精度。
![射線投射圖解](assets/glossary-ray-casting.png)
- Ray Casting：幾何求交；Ray Tracing：模擬光線傳播及材質作用。
- 單張照片本身無法確定深度，需模型表面、深度或另一視角約束。
### 常見問題（三題）
- 單張照片能取得三維座標嗎？需要額外的表面、深度或視角約束。
- 打到多個表面怎麼辦？取最近有效交點並核對遮擋與構件。
- 為什麼交點會偏？相機、畸變、模型及座標對齊誤差。
- 來源：[Vulkan](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Camera_Transformations/02_math_foundations.html)、[Möller & Trumbore（1997）](https://doi.org/10.1080/10867651.1997.10487468)

## Grounding DINO（文字引導物件偵測）
開放詞彙偵測模型，輸入圖片與文字，輸出對應區域矩形框及分數。以預訓練模型搜尋裂縫與鏽蝕，輸入 `crack. rust stain.`，融合圖文特徵、篩選候選框。零樣本使用不必先手動畫框；建立可靠資料集及訓練專用模型仍需標註和驗證。
![Grounding DINO 圖解](assets/glossary-grounding-dino.png)
- 傳統 YOLO 通常採訓練時指定的類別，適合固定類別批次偵測；YOLO-World 也支援開放詞彙。
- 偵測框不能直接提供精確輪廓或裂縫尺寸，需要分割與尺度資訊。
### 常見問題（三題）
- 要先標註嗎？預訓練模型零樣本推論不用，訓練與評估仍需標註。
- 直接得到輪廓嗎？矩形框不是像素級分割。
- 提示詞可以隨便寫嗎？具體物件名稱，並以標註測試資料檢核。
- 來源：[Grounding DINO 論文](https://arxiv.org/abs/2303.05499)、[官方實作](https://github.com/IDEA-Research/GroundingDINO)
