# Blender → Unreal｜AI 轉換遊戲資產

## 背景

3D Artist Seo SeongWoo（@lala_rera）在 Threads 分享 Blender 場景轉成 Unreal Engine 遊戲資料的試驗。原作者指出：只要求 AI 把畫面做得一樣，卻未交代遊戲資產的具體需求及優化規則，會使 AI 自行選擇過多策略，最後品質下降。作者提及 multi UV、color palette、tiling texture 等方法，但未提供完整轉檔程式或量化效能結果。

[原始案例（含街景、遊戲視角及拆分資產圖）](https://www.threads.com/@lala_rera/post/DhraYklD-8C)

## 摘要

案例中的狹長韓國街巷具真實的空間比例；可以看見鐵捲門、招牌、冷氣支架、電纜、機車與潮濕地面反射。另一畫面展示拆開排列的建物和街道物件，可當模組化資產庫的參考。視覺重點在保留各物件合理的位置、材質與使用痕跡，而不是所有東西套同樣的材質或單純降低多邊形。

## 重點

| 專有名詞 | 功能與適用情境 |
|---|---|
| Modular asset／模組化資產 | 建築、牆、窗、冷氣、支架、招牌等分開，保留原世界位置與 pivot；可批次載入、重用。 |
| Multi UV／多組 UV | UV0 保留貼圖座標；需要烘焙光照時另設無重疊 UV1。不是一律需要第二組 UV。 |
| Color palette／色彩調色盤 | 給小型無紋理零件使用色票或頂點顏色；獨特招牌、污漬、磚紋不得因此消失。 |
| Tiling texture／平鋪貼圖 | 混凝土、磁磚、金屬等重複材質可共用高解析度圖，依真實尺度設定 UV；避免明顯接縫與過度重複。 |
| Texture baking／材質烘焙 | 把 Blender 程序材質轉成可移植貼圖。Base Color、Normal、Height、AO、Roughness、Metallic、Emissive 分別保留用途；不可把動態燈光烘進 Base Color。 |
| Mesh instancing／網格實例化 | 只對完全相同的幾何與材質重用網格；不同店家招牌、磨損、變形不得被合併成同一件。 |
| LOD／細節層級 | 保留完整母檔，另做可逆遠景代理。近景使用原始幾何與貼圖，任何畫質減損都需先取得批准。 |

## 可執行流程

1. 凍結原 Blender 母檔與資產清單。記錄原物件 ID、世界座標、pivot、網格／材質數、UV、貼圖尺寸、各通道和雜湊。
2. 先選一棟包含透明玻璃、外牆、鐵捲門、招牌、冷氣和騎樓的代表性建物做對照。將建物、街道物件、獨立光源分組。
3. 保留原始場景的 UV 和材質，針對程序材質烘焙各必要通道。Normal 確認切線空間與綠通道方向；Height 若引擎不支援原流程則保留原圖及對應重建方案；AO、Roughness、Metallic、Normal 等資料圖使用非色彩輸入，Base Color 和有顏色的 Emissive 使用符合來源的色彩空間。透明、濕地、玻璃、招牌自發光分開處理。
4. 以目標平台匯出：Unreal 使用 FBX／支援的匯入器，進引擎手動或程式接回材質通道；網頁使用 GLB/glTF。Blender 原始程序節點不保證一比一轉移，glTF 核心也沒有通用 Height 通道；不可假稱已完整渲染。輸出 manifest 記錄每項資產、通道與對應關係。
5. 驗證單棟後再批次處理全街。先測不失真優化（實例化、相同材質共用、分區串流和視錐裁切），再測另存的 LOD／貼圖壓縮候選。原始檔與貼圖永遠保留；需要減損近景時另取得批准。
6. 使用同機位、同焦距、相近曝光與光源，做日景／夜景全景、街區中景、外牆與招牌近景對照。瀏覽中實測移動、碰撞、各光源開關、材質及掉幀，不能只看匯出成功。
7. 分離品質驗收和效能門檻：先守住品質，再在合格候選中比較效能。若不合格，回到保存的上一版。

## 驗收表

| 檢查項目 | 可重複驗收 |
|---|---|
| 幾何 | 原始物件與匯出對照表；缺失零件、錯位、尺度／法向量、錯誤穿插逐項確認。近景主體保持原幾何。 |
| 材質 | 以原貼圖清單及 SHA-256 證實原檔保留；在引擎內確認實際讀取、UV、解析度與所有必要通道，檢查細字及粗糙度反射。 |
| 光影 | 每盞招牌燈在世界座標獨立控制，陰影及反射合理；動態燈光不靠整張畫面閃爍。 |
| 畫質 | 同機位渲染逐項對照，重大差異 0；可測 SSIM 或影像誤差輔助，但不能取代材質、招牌和幾何人工檢查。 |
| 效能 | 同裝置、解析度、固定走線測 60 秒，紀錄 FPS 中位數、1% low、幀時間 P95、載入時間、記憶體／VRAM 與 draw calls。初始示例門檻可設定 60/30 FPS（桌面/手機），實際由平台和使用者確認。 |

## 給 AI 的可重用提示詞

```text
將現有的 Blender 場景轉換為可在指定目標引擎執行的資產。
先讀原始模型與貼圖、目標引擎、目標設備及品質/效能門檻。
保留完整原模型、世界座標、原 UV、材質、貼圖解析度及招牌原字。
分類為建物、重複構件、獨特標識、地面和獨立燈光；
對程序材質逐通道烘焙並確實接回引擎，註明不支援通道的替代方案。
先轉一棟並在引擎實際渲染日夜全景、中景、近景做 AB 對照。
確認後才全街批次輸出，用 manifest 檢核資產、材質、貼圖與 SHA。
初次優化只採無畫質減損的策略：相同物件實例化、共用素材、分區載入；
保留母檔，LOD 與壓縮是獨立候選，不擅自降低近景品質。
以固定相機路線實測幀率、幀時間、記憶體、載入、draw calls。
不合格則修正或回退。僅在實際引擎的畫面與互動測過後交付。
```

## 心得

這與跨平台展示既有街區模型的問題直接相關。AI 要同時知道「哪些要維持」、「哪些可優化」、「怎麼判斷是否優化成功」。將美術、幾何資料、材質資料、即時光照與執行效能分開規格化，才能在不同引擎重複使用。原作者的經驗提醒我們：不要把最佳化當成泛用指令，先定義品質，再測效能。

官方參考：[Blender 烘焙](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) · [Blender glTF 2.0](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) · [Unreal FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine) · [Unreal Instanced Static Mesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-static-mesh-component-in-unreal-engine) · [Unreal LOD](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-static-mesh-lods-using-fbx-in-unreal-engine)。


## 圖像參考

![Seo SeongWoo 原始街巷展示影片封面](assets/study-43-case.jpg)

Seo SeongWoo 原始街巷展示影片封面 [來源](https://www.threads.com/@lala_rera/post/DhraYklD-8C)

## 流程圖

![Blender 場景轉 Unreal 資產的建議流程與驗收。](assets/study-43-workflow-illustrated.png)

Blender 場景轉 Unreal 資產的建議流程與驗收。
