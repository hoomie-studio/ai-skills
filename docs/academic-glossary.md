# 學術詞彙

## 收錄方式
- 總表：復古 Windows 95 控制台風格，單一深藍標題列與灰色外框，白底內部直接排列圖示，不使用欄間隔線；視窗置於右側內容區最上方，分類以全部／概念／方法／AI 模型／指標頂部按鈕切換，詞彙統一四欄排列，手機窄螢幕自然換成兩欄。底部顯示目前詞彙數量。每個詞彙有代表實際物件或運作原理的獨立像素圖示（不在圖示內寫字），下方顯示中英文名稱及短定義；可搜尋、按類別篩選。
- 詞彙內容：一句定義、情境與問題、運作原理（技術圖解）、相關方法比較、使用情境、常見問題（每詞三題）、來源與相關詞彙。
- 圖示使用原創像素風：奶油白、灰黑實體輪廓、適量黃與藍綠色，透明背景；不複製參考圖文字或整頁紫色。
- 一般術語以建物攝影測量、室內空間或日常物件作具體例子，只有橋檢專題本身需要時才採橋梁例子。原有封面維持上下版，新詞彙試用左側女生提問、右側男生回答的對話場景與右側技術流程；手機上下排列。正文另放真實照片、軟體截圖或擬真應用對照圖。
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

## 3D Gaussian Splatting (3DGS)（三維高斯潑濺）
3DGS 是一種新視角合成與場景表示方法。它以大量具有中心位置、尺度、方向、透明度與顏色的三維高斯橢球描述場景，再依相機視角將高斯投影到影像並合成。

![3D Gaussian Splatting (3DGS) 左問右答與技術圖](assets/glossary-3dgs-cover-v2.png)

### 為什麼需要這個概念？
如果從不同角度拍下同一棟建物，希望用瀏覽器自由觀看，傳統方式會建立帶貼圖的三角網格。3DGS 不必先生成明確的三角表面，也可以在已拍攝範圍附近呈現接近照片的外觀，尤其能保留細碎植物、玻璃反光等複雜視覺細節。

### 同一個建物如何呈現？
![同一個建物如何呈現？](assets/glossary-case-3d-representation.png)

左：新視角外觀；中：高斯橢球構成的場景表示；右：以三角面描述表面的 Mesh。這是表示方式的對照，不是實測重建結果。

### 如何運作
1. 由多視角影像估計相機姿態，常用 SfM 與稀疏點雲初始化。
2. 調整各高斯的中心、方向、尺度、透明度及顏色，使渲染影像貼近原照片，並增密或刪除高斯。
3. 將高斯投影至目標相機影像，依深度與透明度合成。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|3DGS|高斯橢球與透明度|新視角、場景瀏覽|
|3D Mesh|相連的頂點、邊與面|可編輯表面、尺寸量測與碰撞|
|NeRF|神經網路表示輻射場|沿射線取樣合成影像|

### 應用情境
適合數位城市展示、虛擬展覽與室內探索。要求精確量測、碰撞或任意光照重算時，仍需由可靠幾何、尺度與額外材質／光照模型驗證；標準 3DGS 的光照外觀大多來自訓練影像。

### 常見問題（三題）
- 一定需要先做 SfM 嗎？ 經典 3DGS 以校正相機與稀疏點初始化；其他變體可採不同初始化，但位置與姿態仍很重要。
- 可以直接測量牆面長度嗎？ 標準高斯不提供唯一明確的實體表面。需先建立或估計可驗證的表面及尺度。
- 為何換光線不一定真實？ 模型主要學習拍攝期間的外觀，任意重新打光需要額外的材質和光照分離方法。

- 來源：[Kerbl et al.（2023）：原論文與專案](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)、[官方參考實作](https://github.com/graphdeco-inria/gaussian-splatting)

## 3D Mesh（三維網格）
3D Mesh 由三維頂點、相連的邊及多邊形面組成，用於明確描述物體表面。常見的 Triangular Mesh 以三角面構成網格。

![3D Mesh 左問右答與技術圖](assets/glossary-3d-mesh-cover-v2.png)

### 為什麼需要這個概念？
攝影測量生成的是一群具有三維座標的點。要在網頁上展示、選取一個窗戶、編輯外牆或計算表面積，就可以進一步把點組成具有拓樸關係的表面，並將影像或紋理貼到網格上。

### 點與面有什麼差別？
![點與面有什麼差別？](assets/glossary-case-3d-representation.png)

同樣的建物，左為外觀、中為高斯表示，右為三角網格表面。Mesh 的線條展示各頂點如何連成可編輯的面。

### 如何運作
1. 取得三維頂點，例如攝影測量點雲或手動建模。
2. 透過表面重建或建模連接頂點成多邊形，檢查孔洞、法線與拓樸。
3. 建立 UV 或材質，再映射照片或貼圖；視需要簡化面數。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Point Cloud|離散三維點|描述量測點分布|
|3D Mesh|相連的面|明確表面與幾何操作|
|3DGS|帶透明度的高斯|照片般的新視角呈現|

### 應用情境
適合建物模型、WebGL／3D Tiles、表面積計算及 Ray Casting。網格尺寸要有真實尺度，孔洞與重建偏差也會影響量測。

### 常見問題（三題）
- 網格越密就越準嗎？ 不一定。面數多可保留細節，但錯誤的觀測或表面重建仍可能造成偏差。
- 貼圖算三維幾何嗎？ 不是。顏色與材質附著在網格表面，實體形狀由頂點和面決定。
- 為何需要簡化面數？ 減少記憶體、傳輸與渲染成本；應檢查簡化後的輪廓與幾何誤差。

- 來源：[Blender：Mesh Structure](https://docs.blender.org/manual/en/5.2/modeling/meshes/structure.html)、[Kerbl et al.：3DGS 專案](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)

## Radial Distortion（徑向畸變）
徑向畸變是鏡頭使像點的位置隨其距離光學中心而改變的變形。對理想針孔相機而言，直線應保持直線；畸變則可能使影像邊緣的直線彎曲。

![Radial Distortion 左問右答與技術圖](assets/glossary-radial-distortion-cover-v2.png)

### 為什麼需要這個概念？
拍攝建物立面時，明明水平的窗框在照片邊緣卻向外鼓起或向內凹。廣角鏡頭尤其容易看見此現象，若直接拿未校正像點進行空三，攝影測量的射線方向便可能錯誤。

### 桶狀與枕狀畸變
![桶狀與枕狀畸變](assets/glossary-case-radial-distortion.png)

由左至右比較桶狀、理想直線、枕狀影像。針對同一建物的窗格，觀察越靠邊緣越明顯的對稱彎曲。

### 如何運作
1. 以相機內方位將像素轉成規一化座標 (x, y)，計算 r² = x² + y²。
2. 常用 Brown–Conrady 模型的徑向倍率為 1 + k₁r² + k₂r⁴ + k₃r⁶；以校正影像估計 k₁、k₂、k₃。
3. 使用估計參數將畸變影像重映射，或在空三中直接納入畸變相機模型。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|桶狀畸變|邊緣向外鼓起|廣角變形常見|
|枕狀畸變|邊緣向內凹|部分長焦鏡頭可見|
|切向畸變|非徑向對稱成分|鏡片偏心等因素|

### 應用情境
建物攝影測量、空拍相機校正、正射影像與尺寸量測。可用多角度棋盤格或符合幾何限制的影像估計參數。

### 常見問題（三題）
- 透視變形也是徑向畸變嗎？ 不是。正常透視投影會使平行線在消失點相交，但三維直線在理想針孔影像中仍為直線。
- k₁ 一定是負值嗎？ 不一定，正負依畸變種類與模型使用的映射方向而異。
- 可以只靠一張照片校正嗎？ 不能保證穩定。通常用多張不同姿態的校正影像，檢查重投影誤差。

- 來源：[OpenCV：Camera Calibration](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html)、[OpenCV：校正原理](https://docs.opencv.org/3.4.20/d4/d94/tutorial_camera_calibration.html)

## Tangential Distortion（切向畸變）
切向畸變又稱偏心畸變（decentering distortion），由鏡頭組件未完全對準等因素造成。它使像點產生與影像位置相關、非純徑向對稱的偏移，通常以 p₁、p₂ 表達。

![Tangential Distortion 左問右答與技術圖](assets/glossary-tangential-distortion-cover-v2.png)

### 為什麼需要這個概念？
如果棋盤格在某一側變形較大，徑向模型未必能完全解釋剩餘的偏移。相機校正會同時估計徑向與切向係數，讓三維點預測的像點與實際觀測更吻合。不能單靠肉眼判斷畸變種類。

### 為何同一張圖的兩側變形不一致？
![為何同一張圖的兩側變形不一致？](assets/glossary-case-tangential-distortion.png)

左：非對稱的棋盤格變形情境；右：校正後方格恢復規則。實際偏移需用校正資料估計，不以照片外觀直接判定切向畸變。

### 如何運作
1. 使用不同姿態的棋盤格影像取得已知角點及觀測像點。
2. 在規一化座標中，標準模型加入 Δx = 2p₁xy + p₂(r²+2x²)，Δy = p₁(r²+2y²) + 2p₂xy。
3. 與徑向係數及內方位一起估計，再檢查不同影像的重投影誤差。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Radial|k₁、k₂、k₃ 等|相對中心的徑向倍率|
|Tangential|p₁、p₂|偏心造成的非對稱位移|

### 應用情境
適用高精度相機校正與近距離攝影測量；是否保留切向參數須檢查模型的擬合及獨立資料結果。

### 常見問題（三題）
- 切向畸變就是影像斜拍嗎？ 不是。斜拍是相機姿態與透視投影，偏心畸變是鏡頭成像偏差。
- p₁、p₂ 一定不為零嗎？ 不一定，鏡頭設計及個別相機狀態不同，須依校正結果決定。
- 為何兩種畸變通常一起估計？ 像點偏移可能同時受到兩種效應影響；聯合調整可避免任一類係數代償其他誤差。

- 來源：[OpenCV：相機模型與畸變係數](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html)、[OpenCV：校正教學](https://docs.opencv.org/3.4.20/d4/d94/tutorial_camera_calibration.html)

## Perspective Projection（透視投影）
透視投影（中央投影）將三維點沿著通過單一相機中心的射線映射到影像平面。影像上物件的大小與其相對相機的深度有關。

![Perspective Projection 左問右答與技術圖](assets/glossary-perspective-projection-cover-v2.png)

### 為什麼需要這個概念？
站在建物旁拍攝長廊時，近處窗框看起來較大，遠處窗框較小；兩側原本平行的線可能在消失點匯聚。這是正常透視，並非鏡頭徑向畸變。攝影測量利用這種投影關係，把三維點與二維像點連結起來。

### 同一建物的透視與正交視角
![同一建物的透視與正交視角](assets/glossary-case-camera-projection.png)

左：透視視角，近端放大、遠端縮小，縱深方向的平行邊在影像中逐漸收斂。右：正交視角，對應邊維持平行、尺度不隨深度改變。

### 如何運作
1. 根據相機外方位把世界座標點轉成相機座標 (Xc, Yc, Zc)。
2. 理想針孔模型投影為 x = Xc/Zc、y = Yc/Zc。再由焦距及主點轉成像素，如 u = fx·x + cx。
3. 若要精確匹配真實相機，加入鏡頭畸變模型；用多視角觀測解算三維位置。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Perspective|射線通過相機中心|真實照片、SfM|
|Orthographic|平行射線|模型立面、工程圖|
|Projective Transformation|平面之間的單應性|斜拍平面校正|

### 應用情境
相機標定、SfM、三維渲染與照片投影貼圖。透視影像的像素距離不等同物體真實距離；量測需尺度與幾何資訊。

### 常見問題（三題）
- 為何越遠越小？ 分母是相機深度 Zc，物件同樣大小但深度越大，投影尺寸通常越小。
- 透視與單應性相同嗎？ 前者描述三維到二維成像；後者常描述同一平面跨兩張影像的關係。
- 透視可以直接量長度嗎？ 需要知道尺度、相機姿態與深度或已知表面，否則可能得到不同實體大小。

- 來源：[OpenCV：Pinhole Camera Model](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html)、[Blender：Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html)

## Orthographic Projection（正交投影）
正交投影是一種平行投影，投影射線垂直於投影平面。沿同一方向觀察時，物件的尺度不會因與觀察平面的距離改變。

![Orthographic Projection 左問右答與技術圖](assets/glossary-orthographic-projection-cover-v2.png)

### 為什麼需要這個概念？
完成建物 3D Mesh 後，如果想比較一樓和三樓窗戶的立面位置，就可切成正交視角，避免近大遠小。若要比較實際尺寸，仍須選擇與立面對齊的投影平面，且模型必須有正確尺度。

### 正交視角如何消除近大遠小？
![正交視角如何消除近大遠小？](assets/glossary-case-camera-projection.png)

左為透視投影，右為正交投影；注意屋頂兩側的平行邊與前後端比例。正交投影在相同視向中不會依深度縮放。

### 如何運作
1. 選擇要觀察的投影方向，例如面向立面的法線方向。
2. 將三維點沿平行且垂直投影面的射線映射到平面；保留相應的兩個平面座標。
3. 設定統一的比例與範圍，建立立面、平面或剖面外觀，依需求標定量測。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Orthographic|平行投影；深度不改變比例|建築立面、CAD|
|Perspective|中央投影；深度改變比例|照片、一般 3D 相機|
|Orthophoto|將攝影影像校正為地圖幾何|地理套疊與量測|

### 應用情境
建築立面檢視、工程製圖、3D 模型視覺比較。正射影像製作還需地理座標及地形／表面校正，不只是把畫面切成 Orthographic。

### 常見問題（三題）
- 正交投影與正射影像完全一樣嗎？ 不完全。正交投影是幾何成像方式；正射影像還需改正相機姿態與地形變形，通常具有地圖座標。
- 斜面在正交圖上能量真實長度嗎？ 只能直接量投影平面的長度，斜向表面會縮短，需三維資料求真正長度。
- 為什麼 CAD 愛用正交？ 不同深度的同尺寸物件不會因遠近改變畫面比例，便於工程讀圖。

- 來源：[Blender：Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html)、[OpenCV：Camera Calibration and 3D Reconstruction](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html)

## 2D Similarity Transformation（二維四參數相似轉換）
二維相似轉換使用兩個平移參數 (tx, ty)、一個旋轉角 θ 與一個等比例尺度 s，把一套平面座標轉成另一套。轉換保留角度和長寬比例。

![2D Similarity Transformation 左問右答與技術圖](assets/glossary-similarity-transform-cover-v2.png)

### 為什麼需要這個概念？
同一棟建物的兩份平面圖可能原點不同、方向不同，比例也不一樣。若兩者形狀已一致，只需要把它們旋轉、縮放和移到同一位置，就可以使用四參數相似轉換，避免不必要的拉伸。

### 同一份平面圖的四種轉換
![同一份平面圖的四種轉換](assets/glossary-case-2d-transform.png)

左上原圖、右上相似轉換、左下仿射轉換、右下投影轉換。相似轉換只改大小、方向與位置，原本的直角及比例仍保留。

### 如何運作
1. 在原始平面與目標平面找至少兩組不同位置的對應點。
2. 建立公式 p′ = sR(θ)p + t，估計 s、θ、tx、ty；有多個點時可用最小平方法。
3. 將所有座標轉換，使用未參與求解的檢核點計算位置誤差。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Similarity|4 參數|保留角度與形狀比例|
|Affine|6 參數|允許不同方向伸縮及剪切|
|Projective|8 參數|允許平行線收斂|

### 應用情境
平面圖套疊、同一場景的影像配準、平面座標系對齊。若真的存在剪切或透視，不應用相似轉換強行擬合。

### 常見問題（三題）
- 四參數是哪四個？ tx、ty、θ、s。
- 至少要幾個點？ 無反射的理想 2D 相似轉換至少兩個不同對應點；更多控制點有助檢查穩定性。
- 長寬會分開改變嗎？ 不會，x 和 y 共用同一尺度。

- 來源：[OpenCV：Geometric Transformations](https://docs.opencv.org/4.9.0/dd/d52/tutorial_py_geometric_transformations.html)、[PROJ：Helmert Transformation](https://proj.org/en/stable/operations/transformations/helmert.html)

## 2D Affine Transformation（二維六參數仿射轉換）
二維仿射轉換可用 2×3 矩陣表示，共六個自由參數。它允許平移、旋轉、不同方向縮放及剪切，保留直線及平行性，但不必保留角度與距離比例。

![2D Affine Transformation 左問右答與技術圖](assets/glossary-affine-transform-cover-v2.png)

### 為什麼需要這個概念？
將同一張建築平面圖掃描兩次，有可能其中一張在水平與垂直方向縮放程度不同，或出現剪切。相似轉換只能等比例縮放，無法完全補償這種變形；六參數仿射轉換則可以調整。

### 何時需要比四參數更自由？
![何時需要比四參數更自由？](assets/glossary-case-2d-transform.png)

左上原圖、右上相似、左下仿射、右下投影。左下矩形可變為平行四邊形，角度和長寬比可改變，但對邊仍平行。

### 如何運作
1. 選取至少三組不共線的對應點，分布於圖面不同區域。
2. 以 x′ = a₁x + a₂y + tx、y′ = b₁x + b₂y + ty 建立六個未知參數；用對應點求解。
3. 將所有點或影像轉換並重採樣；以獨立點檢核變形及殘差。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Similarity|4 參數|等比尺度、保留角度|
|Affine|6 參數|非等比伸縮及剪切|
|Projective|8 參數|平行線可不再平行|

### 應用情境
影像配準、掃描平面圖套疊及局部地理資料對齊。當實體長度或角度是研究重點，應確認實際變形是否合理，不宜只追求殘差較小。

### 常見問題（三題）
- 六參數是哪一些？ 四個線性矩陣係數 a₁、a₂、b₁、b₂，加上 tx、ty。
- 至少要幾個控制點？ 三組不共線的平面對應點。
- 可以修正真正的斜拍透視嗎？ 一般不夠，因為仿射仍保留平行線；斜拍平面常使用單應性。

- 來源：[OpenCV：Affine Transformation](https://docs.opencv.org/4.9.0/dd/d52/tutorial_py_geometric_transformations.html)

## 2D Projective Transformation（二維八參數投影轉換（單應性））
二維投影轉換（Homography，單應性）描述兩平面座標之間的投影關係。以 3×3 齊次矩陣 H 表示，矩陣整體倍數不影響結果，因此有八個獨立自由參數。

![2D Projective Transformation 左問右答與技術圖](assets/glossary-projective-transform-cover-v2.png)

### 為什麼需要這個概念？
斜拍一張貼在建築物牆上的矩形告示，影像上可能呈梯形。若告示位於同一平面，找出四個角點及其正面目標位置，就能把斜拍影像轉成正面矩形；不同深度的窗台、突出物不能用同一矩陣保證正確。

### 如何把斜拍平面拉正？
![如何把斜拍平面拉正？](assets/glossary-case-2d-transform.png)

左上原圖、右上相似、左下仿射、右下投影。右下對邊可能不再平行；可利用平面四角的對應關係將變形逆轉。

### 如何運作
1. 在同一個平面上的原圖與目標平面選取至少四組對應點，任三點不共線。
2. 令齊次座標 p′ ∼ Hp；利用對應關係求 H 的八個自由參數，必要時採用 RANSAC 排除誤匹配。
3. 以逆向映射和重採樣轉換整張影像，檢查平面上的額外對應點。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Similarity|4 參數|保留比例、角度|
|Affine|6 參數|保留平行線|
|Projective|8 參數|保留直線，允許平行線收斂|

### 應用情境
斜拍文件校正、同一平面立面配準、部分影像拼接。真正非平面且有視差的場景需相機模型、三維表面或其他處理。

### 常見問題（三題）
- 九個矩陣值為何只有八參數？ 齊次座標只關心比例；H 乘任意非零共同倍率，投影位置相同。
- 為何要四個角點？ 每組對應點提供兩個獨立方程式，四組可提供八個約束，且不能退化成共線配置。
- 可用一張斜拍影像建立完整三維建物嗎？ 不能。單應性適用平面映射，無法單獨恢復非平面物件的完整三維深度。

- 來源：[OpenCV：Perspective Transformation](https://docs.opencv.org/4.9.0/dd/d52/tutorial_py_geometric_transformations.html)、[OpenCV：Camera Calibration and Homography](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html)

## 3D Rigid Transformation（三維六參數剛體轉換）
三維剛體轉換由三個平移分量及三個獨立旋轉自由度構成。公式 P′ = RP + t，其中 R 是正交旋轉矩陣且 det(R)=1。物體距離、角度及尺度都保持不變。

![3D Rigid Transformation 左問右答與技術圖](assets/glossary-rigid-transform-cover-v2.png)

### 為什麼需要這個概念？
兩次用已正確定尺度的掃描設備拍攝同一棟建物，但兩套點雲的原點和方向不同。只要實際尺寸相同，就可用剛體轉換對齊，無需重新拉伸樓層或窗戶。

### 固定尺寸的兩個模型如何對齊？
![固定尺寸的兩個模型如何對齊？](assets/glossary-case-3d-transform.png)

左上原始建物，右上剛體轉換只改方向與位置；左下等比尺度改變，右下非等比變形。比較同一物件的輪廓及參考格線。

### 如何運作
1. 選取同名且至少三個不共線的三維對應點，確認模型尺度一致。
2. 以 R 與 t 最小化對應點距離，常用 SVD 求最佳剛體配準或以 ICP 迭代更新對應。
3. 對整個模型套用 R、t，再用獨立點或表面距離驗證對齊效果。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Rigid|6 自由度|位置與方向；尺寸固定|
|Helmert|7 自由度|另允許統一尺度|
|3D Affine|12 參數|允許不同方向伸縮及剪切|

### 應用情境
不同期點雲配準、掃描模型合併、相機姿態與坐標系變換。做變形監測時應避免以可變尺度或剪切掩蓋真實變化。

### 常見問題（三題）
- 六參數是哪些？ tx、ty、tz 與三個獨立旋轉自由度；旋轉矩陣九個元素並非九個自由參數。
- 與相機外方位有關嗎？ 相機位置與姿態也使用三個位置與三個方向自由度；定義與旋轉慣例須一致。
- 能修正兩個模型尺度不一嗎？ 不能。需確認是否是尺度問題，必要時採七參數相似轉換。

- 來源：[Open3D：Transformation](https://www.open3d.org/docs/release/tutorial/geometry/transformation.html)、[PROJ：Helmert transform](https://proj.org/en/stable/operations/transformations/helmert.html)

## 3D Helmert Transformation（三維七參數赫爾默特轉換）
三維七參數 Helmert 轉換（3D Similarity Transformation）以三個平移、三個獨立旋轉及一個共同尺度將兩套三維座標對齊，保持形狀與角度、允許整體大小改變。

![3D Helmert Transformation 左問右答與技術圖](assets/glossary-helmert-transform-cover-v2.png)

### 為什麼需要這個概念？
SfM 可先重建一個相對三維模型，但模型坐標原點、方向和尺度未必等於測量座標。若有在兩個坐標系中可辨認的地面控制點，就可求七參數，把相對模型轉到實地坐標，以公尺描述建物位置。

### 相對模型如何進入實地座標？
![相對模型如何進入實地座標？](assets/glossary-case-3d-transform.png)

上排原始與剛體轉換，左下統一尺度放大，右下是非等比／剪切的仿射情境。Helmert 對應左下：轉換後各方向比例一致。

### 如何運作
1. 在相對模型與實地坐標中取得至少三組不共線的三維同名點，控制點分布越充分越好。
2. 求解 P′ = t + sRP。三個平移 tx, ty, tz、三個旋轉與一個尺度 s。大地測量常以 ppm 表示尺度差，並須確認旋轉慣例。
3. 把參數套用至所有點；以未參與求解的檢核點分別評估平面與高程誤差。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|3D Rigid|6 自由度|尺度固定為 1|
|3D Helmert|7 自由度|單一等比尺度|
|3D Affine|12 參數|可改變形狀及比例|

### 應用情境
攝影測量自由網定向與地理定位、地心直角坐標基準轉換、點雲模型配準。若對應的是含角度的大地經緯度，要先確認使用的坐標表示與轉換流程。

### 常見問題（三題）
- 七個參數是哪七個？ tx、ty、tz；三個旋轉；尺度 s。
- 最少要幾個點？ 理想無退化條件下至少三組不共線三維點；實務常使用更多均勻分布的控制點並獨立檢核。
- 14 參數是什麼？ 時間相依的 Helmert 可在七個靜態參數之外加入七個變化率，用於不同時期的參考框架。

- 來源：[PROJ：Helmert transformation](https://proj.org/en/stable/operations/transformations/helmert.html)、[PROJ：七與十四參數練習](https://proj.org/en/stable/tutorials/EUREF2019/exercises/helmert.html)

## 3D Affine Transformation（三維十二參數仿射轉換）
三維仿射轉換採 P′ = AP + t，其中一般非奇異 3×3 矩陣 A 有九個係數，平移向量有三個，共十二參數。它可旋轉、非等比縮放、剪切與平移；直線與平行性保留，但形狀與角度可能改變。

![3D Affine Transformation 左問右答與技術圖](assets/glossary-3d-affine-transform-cover-v2.png)

### 為什麼需要這個概念？
若兩份建物三維模型在水平和垂直方向各有不同系統性變形，七參數只提供一個共同尺度，可能無法修正。十二參數仿射可增加自由度，但也可能把真正的建物變形錯當成坐標誤差，必須先確認用途。

### 十二參數能改變什麼？
![十二參數能改變什麼？](assets/glossary-case-3d-transform.png)

右下展示非等比伸縮與剪切的 3D 仿射情境。比較左上原始模型、右上剛體、左下共同尺度的 Helmert：仿射允許各方向不同程度的變形。

### 如何運作
1. 找至少四組不共面的三維同名點，並檢查空間分布及控制點品質。
2. 以 P′ = AP + t 的三個分量方程式求九個線性係數與三個平移；用更多點估計殘差。
3. 檢查轉換是否保留預期形狀、方向尺度與獨立檢核精度，避免過度擬合。

### 相關技術比較
|名稱|核心概念|用途或差異|
|---|---|---|
|Rigid|6 自由度|不改尺寸及角度|
|Helmert|7 自由度|統一尺度，不改形狀|
|3D Affine|12 參數|允許非等比尺度及剪切|

### 應用情境
校正某些系統性三維座標變形、影像體積配準。若目的是精密測量或實際變形監測，通常優先測試剛體與相似模型；只有有證據支持非等比變形時才增加自由度。

### 常見問題（三題）
- 十二參數如何計算？ 3×3 一般線性矩陣九係數，再加三軸平移。
- 至少需要幾個點？ 四個不共面的點對可提供十二個獨立座標方程；點共面會造成三維某方向約束不足。
- 誤差最低一定比較好嗎？ 不一定，自由度較多容易降低控制點殘差，但可能破壞實際形狀。應比較獨立檢核點誤差。

- 來源：[Open3D：Transformation](https://www.open3d.org/docs/release/tutorial/geometry/transformation.html)、[PROJ：Helmert transform（比較相似轉換）](https://proj.org/en/stable/operations/transformations/helmert.html)
