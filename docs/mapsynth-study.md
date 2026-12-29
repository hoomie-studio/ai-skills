# MapSynth：用數學生成 PBR 材質

[原影片｜Root Cause](https://www.instagram.com/reel/Dhf_yG9h2_g/) · [MapSynth 官方專案](https://github.com/xirtus/Mapsynth)

假設你用無人機照片重建一棟建築。遠看外牆很真實，走近後卻看不清磚縫和岩石的裂紋。模型的表面顏色來自照片貼圖（Texture），原始照片沒有拍到的細節，放大貼圖也不會出現。

如果建築中有大量相似的石牆、地磚，每一塊都用高解析度照片儲存，材質檔案也會越來越大。MapSynth 想解決的是這類材質細節與儲存成本的問題。

## MapSynth 如何生成材質？

![岩石材質對比：左掃描，右生成](https://raw.githubusercontent.com/xirtus/Mapsynth/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

左：Poly Haven 掃描材質。右：MapSynth 生成材質。由上而下是同光源渲染、Albedo 和 Normal。近看右側裂紋較規律，真實風化細節仍有差距。[原圖](https://github.com/xirtus/Mapsynth/blob/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

Andreas Xirtus 開發的 MapSynth（MPL-2.0）把材質的生成規則存在程式中。以岩石為例，模擬裂縫、風化及碎片分布，再按照指定解析度輸出貼圖。調整隨機種子，就能在相同材質規則下生成不同的表面。

輸出的 PBR（物理式渲染）貼圖各自記錄表面特性：Albedo 表示顏色、Normal 表示微小凹凸的方向、Roughness 表示反光的粗糙程度、Height 表示相對高度。這些貼圖讓光照下的表面看起來有細節。

## 掃描貼圖與程序式材質

| 項目 | 掃描貼圖 | MapSynth |
|---|---|---|
| 儲存內容 | 四種 1K 掃描 JPEG，11 MB | Rust 程式與擬合曲線，92 KB |
| 解析度 | 固定在原始像素 | 可依需求重新生成，支援平鋪 |
| 取得材質 | 讀取現有貼圖 | 先生成再載入；作者實測四種 1K 材質約 2.8 秒（4 CPU 核心） |

92 KB 是用來生成材質的程式與參數大小，並非最後輸出的貼圖大小。生成時間、GPU 記憶體及渲染效能仍須分別評估。

![兩位角色討論儲存與運算成本，以及生成裂縫與實測的差別](assets/study-mapsynth-dialogue-v2.png)

## 我的學習心得

我認為這種方法適合街景中的石牆、磚牆與鋪面。以實景照片提供顏色、尺度及材質參考，程序式生成可補充重複表面的細節。招牌、特殊污漬和真實裂縫仍需保留原始影像；生成的細節不能當成攝影測量的實測資料。
