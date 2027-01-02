# Blender 大型環境場景｜逐層建構 Workflow

## 背景
Ahad Hossin（@ahadhossin404）的 [Blender Breakdown 原始影片](https://www.instagram.com/reel/DhqSxroO7MT/) 從地面與相機視角開始，逐層建立一座荒廢都市。影片顯示破損高樓、街面瓦礫、人物作尺度基準、植物、環境遮蔽、陽光，以及火煙氣氛，最後形成具有景深、光影和巨物尺度的畫面。作者未公開工程檔、素材來源、節點參數與渲染時間，下列流程為依影片觀察整理的可復現方法。

## 核心 Workflow

| 步驟／影片可見標籤 | 輸入／建模操作 | 輸出／檢查 |
|---|---|---|
| 0. Ground / camera 地面與相機構圖 | 建立世界尺度、地面、主攝影機及消失點；以地標和小型角色測比例 | 基礎灰模；正面廣角中近遠空間清楚，主體大、尺度標記小 |
| 1. Buildings 建築 | 在前中遠景分層放入建築模型，處理破損結構、遮擋和落點 | 主要建築的體量先成立；切換側視及俯視查懸空、穿插、共面錯誤 |
| 2. Details 細節 | 加入瓦礫、車輛、欄杆、地面碎石及角色；近景密度較高、遠景以輪廓為主 | 物件有合理落地及尺度；角色只是場景比例標尺，不搶焦點 |
| 3. Plants 植生 | 在指定區域分布草、藤蔓、樹木；使用密度遮罩控制自然分布 | 同類資產可實例化；禁止散布到需保留的道路、門窗或其他禁區 |
| 4. Ambient occlusion 環境遮蔽 | 檢視 AO pass 或接觸陰影；牆角、瓦礫根部、植生根部有合理明暗 | AO 灰階檢查圖；避免過量乘黑，重要結構可辨 |
| 5. Sunlight 陽光 | 主方向光配合天空／環境光，依建築方向形成長投影；先定曝光再加材質細節 | 陰影一致；主體受光自然，保留遠景空氣透視 |
| 6. Fire and smoke 火與煙 | 原影片加上煙霧與遠景火光提升氣氛。可用局部體積材質與發光區域模擬，分開控制 | 最終場景；視線仍被主要建築與地面引導，不靠特效填滿整個畫面 |

火煙及植物只屬於這個荒廢城市題材。若是現實地點的精確建模，應保留證據支持的構造、環境原貌及已確認的限制；額外場景氛圍另存為獨立美術版本。

## 實作方法（供其他 AI）

- **Collections**：Ground、Buildings、Details、Plants（按需求）、Lights、Atmosphere、Camera 分開管理，母檔與階段版本保留。
- **Blockout**：先用灰模和低成本預覽鎖住空間與透視；灰模應已具有焦點、通路及遠近感。
- **建築**：使用既有或授權模型；幾何優先，材質其次。重複結構可共用網格，獨特構件維持原樣。
- **材質**：依 PBR 通道分工；Base Color、Normal、Height、AO、Roughness、Metallic 等各自負責對應物理特性。輸出前核對貼圖路徑、UV 與解析度。
- **散布**：適合創作性場景時，Geometry Nodes 使用 Distribute Points on Faces 和 Instance on Points，固定 seed、密度遮罩、間距與旋轉範圍。實景重建依實際照片決定是否散布。
- **渲染**：同相機輸出灰模、材質、AO、主光、氣氛前後以及最終合成，方便定位失敗是幾何、材質還是打光。
- **優化**：先用 instancing、材質共用和視錐裁切，原始幾何及貼圖全保留；遠景代理、壓縮等另存經驗收的版本。

## 驗收

| 檢查 | 通過條件 |
|---|---|
| 空間構圖 | 中心透視一致，建物與小型尺度基準有清楚的比例對比 |
| 幾何合理 | 物件無未授權新增、浮空或明顯穿插；原始築構保留 |
| 層級與可重現性 | 每個 Collection 可單獨顯示；同相機逐階段輸出對照；參數及 seed 保存 |
| 真實材質光影 | 近景仍有可辨識的材質細節；同方向光有一致投影、明暗合理 |
| 實際執行 | 最終渲染實際開啟查看；若是即時場景，另測相機移動、光源開關、效能與記憶體 |

## AI Agent 提示詞

> 以提供的參考圖、已有模型以及原始貼圖為唯一幾何依據，建立大型都市場景。先鎖定正面中心投影相機、尺度及灰模構圖；使用 Collections 逐層完成 Ground、Buildings、Details、可選 Plants、Lights、Atmosphere。每階段保存獨立版本、資產來源與可復現參數，按同機位渲染對照，先驗合理構造，再驗材質及 AO，接著驗陽光與環境光，最後加入符合題材的局部氣氛。植物、火煙、道具與破損僅在創作需求明確時加入，禁止干擾現地資料。完成後正、斜、俯及近景複核；原幾何與貼圖保持可還原，不因效能自行降低品質。只在實際渲染和操作測試合格後交付。

## 心得
大型場景的視覺質感很大部分來自工作順序。鏡頭及空間尺度若還沒建立，後面再堆細節和濾鏡也不會有巨物感。逐層建構是把美術決策拆成可單獨檢查的工作，每個階段都能定位問題並回退，而不是將所有問題混到最後一張成品。

參考：[Blender Render Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html)；[Distribute Points on Faces](https://docs.blender.org/manual/en/5.1/modeling/geometry_nodes/point/distribute_points_on_faces.html)；[Instance on Points](https://docs.blender.org/manual/en/5.0/modeling/geometry_nodes/instances/instance_on_points.html)


## 圖像參考

![Ahad Hossin 原始影格：地面、建築、細節、植生、法線及深度](assets/study-46-build-up-source.jpg)

Ahad Hossin 原始影格：地面、建築、細節、植生、法線及深度 [來源](https://www.instagram.com/reel/DhqSxroO7MT/)

![原始影格：天光、火光、霧與日光、最終調色](assets/study-46-lighting-source.jpg)

原始影格：天光、火光、霧與日光、最終調色 [來源](https://www.instagram.com/reel/DhqSxroO7MT/)

## 流程圖

![依原影片整理的大型環境逐層建構與驗收流程。](assets/study-46-environment-workflow.svg)

依原影片整理的大型環境逐層建構與驗收流程。
