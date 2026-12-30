# 學術詞彙

## 收錄方式
- 總表：復古 Windows 95 控制台風格，單一深藍標題列與灰色外框，白底內部直接排列圖示，不使用欄間隔線；視窗置於右側內容區最上方，分類以全部／概念／方法／AI 模型／指標頂部按鈕切換，詞彙統一四欄排列，手機窄螢幕自然換成兩欄。底部顯示目前詞彙數量。每個詞彙有代表實際物件或運作原理的獨立像素圖示（不在圖示內寫字），下方顯示中英文名稱及短定義；可搜尋、按類別篩選。
- 詞彙內容：一句定義、情境與問題、運作原理（技術圖解）、相關方法比較、使用情境、常見問題（每詞三題）、來源與相關詞彙。
- 圖示使用原創像素風：奶油白、灰黑實體輪廓、適量黃與藍綠色，透明背景；不複製參考圖文字或整頁紫色。
- 一般術語以建物攝影測量、室內空間或日常物件作具體例子，只有橋檢專題本身需要時才採橋梁例子。封面技術圖維持上半部韓漫人物、下半部技術圖解；正文另放真實照片、軟體截圖或擬真應用對照圖。
- 延用現有灰白網頁風格。圖解依共用生圖規範；不加入執行回報、產品推廣或多餘說明。
- 架構參考：[Meshy 攝影測量詞彙頁](https://www.meshy.ai/zh-Hant/3d-glossary/photogrammetry)。

## Ray Casting（射線投射）
沿指定方向發出射線，計算與三維物件的交點。例：建物攝影測量照片中的窗角像素，透過已知相機內外方位轉成世界座標射線，再與已對齊的三角網格求交。射線 P(t)=O+tD，t≥0。O 是起點、D 為方向；D 為單位向量時 t 是距離。最近有效交點為可見表面候選，需檢查遮擋、相機參數、座標對齊及模型精度。
![射線投射圖解](assets/glossary-ray-casting-pixel.png)

![左：在照片上選定窗角。右：從相機中心向該像素投射射線，與建物網格求交，即可定位窗角的三維位置。](assets/glossary-ray-casting-application.png)

左：在照片上選定窗角。右：從相機中心向該像素投射射線，與建物網格求交，即可定位窗角的三維位置。
- Ray Casting：幾何求交；Ray Tracing：模擬光線傳播及材質作用。
- 單張照片本身無法確定深度，需模型表面、深度或另一視角約束。
### 常見問題（三題）
- 單張照片能取得三維座標嗎？需要額外的表面、深度或視角約束。
- 打到多個表面怎麼辦？取最近有效交點並核對遮擋與構件。
- 為什麼交點會偏？相機、畸變、模型及座標對齊誤差。
- 來源：[Vulkan](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Camera_Transformations/02_math_foundations.html)、[Möller & Trumbore（1997）](https://doi.org/10.1080/10867651.1997.10487468)

## Grounding DINO（文字引導物件偵測）
開放詞彙偵測模型，輸入圖片與文字，輸出對應區域矩形框及分數。以預訓練模型搜尋蘋果與馬克杯，輸入 `apple. mug.`，融合圖文特徵、篩選候選框。零樣本使用不必先手動畫框；建立可靠資料集及訓練專用模型仍需標註和驗證。
![Grounding DINO 圖解](assets/glossary-grounding-dino-pixel.png)

![左：原始桌面影像。右：輸入 apple. mug. 的偵測情境，紅框表示蘋果、藍框表示杯子，未指定的筆記本不畫框。](assets/glossary-grounding-dino-application.png)

左：原始桌面影像。右：輸入 apple. mug. 的偵測情境，紅框表示蘋果、藍框表示杯子，未指定的筆記本不畫框。
- 傳統 YOLO 通常採訓練時指定的類別，適合固定類別批次偵測；YOLO-World 也支援開放詞彙。
- 偵測框不能直接提供精確輪廓或裂縫尺寸，需要分割與尺度資訊。
### 常見問題（三題）
- 要先標註嗎？預訓練模型零樣本推論不用，訓練與評估仍需標註。
- 直接得到輪廓嗎？矩形框不是像素級分割。
- 提示詞可以隨便寫嗎？具體物件名稱，並以標註測試資料檢核。
- 來源：[Grounding DINO 論文](https://arxiv.org/abs/2303.05499)、[官方實作](https://github.com/IDEA-Research/GroundingDINO)

## Procedural Texture（程序式紋理）
Procedural Texture 透過座標、數學函數及參數計算材質紋理，不必先準備一張固定的照片貼圖。

重建一棟建物時，木門的照片可能解析度很低。若只是想補出合理的木紋，可以用程序式紋理控制紋理方向、密度與色彩；但生成的紋路不能當成真實門板的量測紀錄。

![原理圖解](assets/glossary-procedural-texture-pixel.png)

![同一扇木門，從左到右為細木紋、較寬的木紋及不同紋路分布；調整程序式參數即可得到不同外觀。](assets/glossary-procedural-texture-application.png)

同一扇木門，從左到右為細木紋、較寬的木紋及不同紋路分布；調整程序式參數即可得到不同外觀。

### 如何運作
1. 取得材質座標（例如物件座標或 UV）。
2. 以噪聲、波形或其他函數產生數值，再映射為顏色或高度。
3. 調整比例、細節和色彩，將紋理接入材質；需要跨軟體時可烘焙成影像。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|影像貼圖|依固定像素取樣|可保留真實照片細節；放大受解析度限制|
|程序式紋理|以函數即時計算|參數可調；生成細節不代表真實量測|

### 應用情境
可用於建物模型的磚牆、木門與水泥紋理，以及需要多種變化的遊戲資產。

### 常見問題（三題）
- 要有原始照片嗎？ 不用。程序式紋理可以從座標與規則生成，也可以與照片混合。
- 為什麼同材質可以長得不同？ 調整座標比例、噪聲細節、偏移量等參數，就能改變分布與尺度。
- 可以直接匯出到其他軟體嗎？ 不一定。節點與材質系統可能不相容，通常可先烘焙成標準貼圖。

- 來源：[Blender：Noise Texture](https://docs.blender.org/manual/en/latest/render/shader_nodes/textures/noise.html)、[Blender：Texture Coordinate](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/texture_coordinate.html)

## Baking（貼圖烘焙）
Baking 是將材質、光照或高面數幾何的表面資訊預先計算，存成可重複使用的貼圖或其他資料。

攝影測量重建的建物雕花可能有數百萬個三角面，直接放進網頁會很重。可以先簡化模型，再烘焙高面數模型的法線等細節到低面數網格，讓外觀看起來接近原來的模型。

![原理圖解](assets/glossary-baking-pixel.png)

![左：高面數石雕；中：簡化後的平面網格；右：套用烘焙的法線貼圖，藉光照重現雕花外觀，實際網格仍維持簡化。](assets/glossary-baking-application.png)

左：高面數石雕；中：簡化後的平面網格；右：套用烘焙的法線貼圖，藉光照重現雕花外觀，實際網格仍維持簡化。

### 如何運作
1. 準備高面數來源模型及具有 UV 的低面數目標模型。
2. 選擇烘焙類型，例如 Normal、Diffuse 或 AO；建立對應影像。
3. 以投射方式計算並儲存貼圖，套回目標模型並檢查接縫、方向與失真。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|即時計算|每次渲染重新計算材質或光照|彈性高、需運算|
|烘焙|預先計算並取樣成貼圖|利於匯出、受貼圖解析度與烘焙條件限制|

### 應用情境
適合 Web 3D、遊戲資產、程序式材質匯出；也可將靜態光照烘焙成 lightmap。

### 常見問題（三題）
- 烘焙後面數會自動變少嗎？ 不會。面數簡化是另一個步驟，烘焙只是將資訊轉存。
- 法線烘焙能保留原本的輪廓嗎？ 不能。法線貼圖保留光照方向的細節，實際輪廓仍取決於低面數網格。
- 為什麼烘焙圖會有黑邊或破圖？ 可能是 UV 接縫、投射距離、模型未對齊或邊界留白不足，需檢查烘焙設定。

- 來源：[Blender：Render Baking](https://docs.blender.org/manual/en/5.3/render/cycles/baking.html)、[Blender：Normal Map](https://docs.blender.org/manual/en/latest/render/shader_nodes/displacement/normal_map.html)

## Bump Map（凹凸貼圖）
Bump Map 透過高度紋理的局部變化擾動表面法線，讓光照呈現細小凹凸，而不移動模型的頂點。

建物外牆的水泥或磁磚縫有細微起伏。如果每個小孔都建成真實幾何，模型會非常龐大。使用灰階高度資料做 Bump，可讓光線看起來像照到凹凸表面。

![原理圖解](assets/glossary-bump-map-pixel.png)

![左：未使用 Bump 的水泥平面；右：使用 Bump 後呈現細小孔洞與砂粒。比較側邊，兩者的幾何輪廓仍相同。](assets/glossary-bump-map-application.png)

左：未使用 Bump 的水泥平面；右：使用 Bump 後呈現細小孔洞與砂粒。比較側邊，兩者的幾何輪廓仍相同。

### 如何運作
1. 準備灰階高度紋理，例如較亮的磁磚、較暗的縫隙。
2. 計算相鄰位置的高度差，將變化轉為局部法線偏移。
3. 渲染時以偏移後的法線計算明暗，調整強度與距離參數。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Bump|由高度變化算出法線|表面細微起伏|
|Normal Map|直接儲存法線方向|細節方向更明確|
|Displacement|移動或細分表面幾何|可改變輪廓|

### 應用情境
適合砂粒、細刮痕、磁磚縫與紙張紋理等近看才注意的細節。

### 常見問題（三題）
- Bump Map 會讓模型變高嗎？ 不會。它只修改渲染使用的法線，幾何、碰撞與外輪廓不會改變。
- 黑色一定是凹、白色一定是凸嗎？ 通常如此，但可以反轉高度方向，實際效果取決於節點設定。
- Bump 與 Height Map 一樣嗎？ Height Map 是高度資料；Bump 是使用高度變化修改法線的方式。

- 來源：[Blender：Bump Node](https://docs.blender.org/manual/en/latest/render/shader_nodes/displacement/bump.html)、[Blender：Displacement](https://docs.blender.org/manual/en/latest/render/materials/components/displacement.html)

## Normal Map（法線貼圖）
Normal Map 是記錄表面法線方向的貼圖，渲染器讀取 RGB 數值後，以對應方向計算光線反射，不必真的增加每處表面細節的幾何。

建物攝影測量的花紋磁磚若被簡化成平面，原來的微小起伏會消失。法線貼圖可把高面數表面方向的資訊轉給低面數模型，讓斜射光呈現類似凹凸的效果。

![原理圖解](assets/glossary-normal-map-pixel.png)

![左：原始浮雕磁磚；中：紫藍色法線方向貼圖；右：用法線貼圖重現花紋明暗的低面數磁磚。法線貼圖改變著色，不提供真實高度。](assets/glossary-normal-map-application.png)

左：原始浮雕磁磚；中：紫藍色法線方向貼圖；右：用法線貼圖重現花紋明暗的低面數磁磚。法線貼圖改變著色，不提供真實高度。

### 如何運作
1. 從高面數模型烘焙法線，或由其他紋理產生法線貼圖。
2. 在常見切線空間貼圖中，RGB 對應局部法線的 X、Y、Z 分量；平坦方向常接近 RGB (128, 128, 255)。
3. 以 Non-Color 讀取影像，透過 Normal Map 節點轉為材質法線並渲染。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Normal Map|RGB 方向資料|不改變幾何輪廓|
|Bump Map|從高度差推算法線|不改變幾何輪廓|
|Displacement|高度或向量位移|可改變幾何|

### 應用情境
可保留建築浮雕、木紋、岩石和金屬表面細節，降低模型網格成本。

### 常見問題（三題）
- 為什麼多數 Normal Map 是紫藍色？ 常見切線空間中，大部分表面法線接近局部正 Z，藍色通道高，紅綠約在中間。
- 為什麼凹凸方向反了？ 不同軟體可能採不同綠色通道方向（OpenGL 與 DirectX），須核對貼圖慣例。
- 能否靠 Normal Map 修正模型尺寸？ 不能。法線只改變著色，實際尺寸與碰撞仍由幾何決定。

- 來源：[Blender：Normal Map](https://docs.blender.org/manual/en/latest/render/shader_nodes/displacement/normal_map.html)、[Blender：Render Baking](https://docs.blender.org/manual/en/5.3/render/cycles/baking.html)

## Diffuse Map（漫反射貼圖）
Diffuse Map 記錄表面的漫反射顏色。它用來描述物件各處的顏色與圖案，不是高度、法線或光澤資料。

攝影測量把建物照片投影到網格後，紅磚、白牆與門牌的顏色可以出現在貼圖中。若目標是可重新打光的 PBR 材質，最好減少原照片中已存在的陰影和高光，避免換光源後出現兩套陰影。

![原理圖解](assets/glossary-diffuse-map-pixel.png)

![左：灰色建物模型；中：紅磚與木門的顏色貼圖；右：套用貼圖後的外觀。顏色不同，模型形狀不變。](assets/glossary-diffuse-map-application.png)

左：灰色建物模型；中：紅磚與木門的顏色貼圖；右：套用貼圖後的外觀。顏色不同，模型形狀不變。

### 如何運作
1. 取得照片或繪製表面色彩，依 UV 對應模型位置。
2. 若需要可重新打光的材質，先盡可能分離陰影和高光。
3. 將貼圖接到相應的漫反射或 Base Color 輸入，搭配 Normal、Roughness 等其他資料。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Diffuse Map|漫反射顏色|傳統材質貼圖可能包含烘焙陰影|
|Base Color / Albedo|PBR 基礎顏色|通常不應含光照陰影；金屬流程下語意與純漫反射不同|
|Normal/Height Map|方向或高度資料|控制表面凹凸效果|

### 應用情境
適合建物外牆、木門、磁磚、招牌等可辨識的外觀；貼圖不改變幾何。

### 常見問題（三題）
- Diffuse Map 跟 Base Color 完全相同嗎？ 在一般非金屬材質常可近似，但不同渲染流程對顏色及光照資訊的定義不同。
- 照片直接當 Diffuse Map 可以嗎？ 可以呈現外觀，但照片包含原光照；如需擬真重新打光，需盡量移除光照干擾。
- Diffuse Map 可以讓磁磚真的凸出嗎？ 不行。需要 Bump、Normal 或 Displacement 等額外資訊。

- 來源：[Blender：Diffuse BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/diffuse.html)、[Blender：Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html)

## Height Map（高度貼圖）
Height Map 是每個位置的標量高度資料，常以灰階影像儲存；像素數值代表相對高度。它可以作為 Bump 或 Displacement 的輸入。

假設要重建建物旁的石板地面，某些位置比其他地方更高。高度貼圖能記錄這些相對高度；若把它交給真正的 Displacement，網格就能沿法線移動，產生可見的高低輪廓。

![原理圖解](assets/glossary-height-map-pixel.png)

![左：石板相對高度的灰階資料；中：尚未位移的平面；右：以高度和比例驅動表面位移，石板與縫隙呈現高低起伏。](assets/glossary-height-map-application.png)

左：石板相對高度的灰階資料；中：尚未位移的平面；右：以高度和比例驅動表面位移，石板與縫隙呈現高低起伏。

### 如何運作
1. 建立高度資料，將相對高度映射為灰階或浮點數值。
2. 設定中間高度與實際位移比例，避免將灰階直接當作公尺。
3. 依需求使用 Bump 僅改著色，或使用具足夠細分的真實 Displacement 改變表面。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Height Map|原始相對高度資料|可供兩種方法使用|
|Bump|依高度差改法線|不移動幾何|
|Displacement|依高度和比例移動表面|能改變輪廓，需足夠網格細分|

### 應用情境
適合地形、石材、磚牆與地面細節。若要量測實際高度，需有標定尺度及可靠原始資料。

### 常見問題（三題）
- 白色代表多高？ 沒有固定公尺數值，必須知道高度範圍、零高度與縮放設定。
- Height Map 能直接取代 DEM 嗎？ 不能。DEM 通常有座標及實際高程；一般材質 Height Map 只是相對高度。
- 為什麼位移後表面仍不夠細？ 網格可能太粗，或貼圖解析度不足；需檢查細分、取樣與位移比例。

- 來源：[Blender：Displacement Node](https://docs.blender.org/manual/en/latest/render/shader_nodes/displacement/displacement.html)、[Blender：Displacement](https://docs.blender.org/manual/en/latest/render/materials/components/displacement.html)

## mIoU（平均交併比）
mIoU（mean Intersection over Union）是語意分割常見的評估指標。先對每個類別計算預測區域與真值區域的交集除以聯集，再將各類別 IoU 等權平均。

假設 AI 在建物照片中分割牆面和窗戶。即使牆面佔大多數、整張照片準確率很高，也可能完全找錯窗戶。mIoU 對每個類別分別評估重疊程度，能更清楚看到小類別是否辨識得好。

![原理圖解](assets/glossary-miou-pixel.png)

![建物分割示例：左上原始影像、右上真值、左下預測、右下錯誤區域（紅色）。黃色為牆面格、藍綠為窗戶格；五格取樣中第四格錯分，對應下方的假設算例，並非整張影像實測數字。](assets/glossary-miou-application.png)

建物分割示例：左上原始影像、右上真值、左下預測、右下錯誤區域（紅色）。黃色為牆面格、藍綠為窗戶格；五格取樣中第四格錯分，對應下方的假設算例，並非整張影像實測數字。

### 如何運作
1. 比較真值分割與預測分割，逐類統計 TP（正確命中）、FP（誤分入本類）、FN（本類漏分）。
2. 計算每一類 IoU = TP ÷ (TP + FP + FN)，亦即交集面積 / 聯集面積。
3. 對納入評估的各類 IoU 計算算術平均。例：五個像素，真值為牆、牆、牆、窗、窗；預測為牆、牆、牆、牆、窗。牆 IoU = 3/4 = 75%，窗 IoU = 1/2 = 50%，mIoU = 62.5%。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Pixel Accuracy|正確像素 / 全部像素|此例 4/5 = 80%|
|IoU|單類交集 / 單類聯集|牆 75%、窗 50%|
|mIoU|各類 IoU 的等權平均|此例 62.5%|

### 應用情境
常用於遙測土地覆蓋分類、建物立面分割、醫學圖像與其他像素級影像辨識。評估時需交代是否包含背景及缺席類別的處理方式。

### 常見問題（三題）
- mIoU 75% 代表每類都 75% 嗎？ 不代表。它是不同類別 IoU 的平均，應同時檢視各類別結果。
- 為何 mIoU 和 Accuracy 不一樣？ Accuracy 將所有像素合併計算；mIoU 先依類別計算交併比再平均，能避免多數類別完全主導結果。
- 某個類別真值和預測都不存在怎麼辦？ 分母為零時 IoU 未定義，需要事先定義排除、忽略或其他處理規則，並遵守所使用評估框架。

- 來源：[TorchMetrics：Mean Intersection over Union](https://lightning.ai/docs/torchmetrics/stable/segmentation/mean_iou)、[TorchMetrics：Jaccard Index](https://lightning.ai/docs/torchmetrics/stable/classification/jaccard_index)
