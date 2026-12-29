# MapSynth：用數學生成 PBR 材質

[原影片｜Root Cause](https://www.instagram.com/reel/Dhf_yG9h2_g/) · [MapSynth 官方專案](https://github.com/xirtus/Mapsynth)

一般的 3D 模型會把拍攝或掃描的照片當作材質貼圖。貼圖有固定解析度，靠近看可能變得模糊。Andreas Xirtus 開發的 MapSynth（MPL-2.0）提供另一種做法：模擬材質形成的過程，再生成貼圖。

例如岩石材質，先模擬裂縫、風化與碎片，再烘焙出能在一般 3D 引擎使用的 PBR 貼圖。解析度和隨機種子都能調整，同一套規則可以生成不同的表面。

![檔案變小，畫面就會更快嗎？／還要看生成時間和渲染成本。](assets/study-mapsynth.png?v=e78de5df)

## 掃描貼圖與程序式材質

| 項目 | 掃描貼圖 | MapSynth |
|---|---|---|
| 儲存內容 | 四種 1K 掃描 JPEG，11 MB | Rust 程式與擬合曲線，92 KB |
| 解析度 | 固定在原始像素 | 可依需求重新生成，支援平鋪 |
| 取得材質 | 讀取現有貼圖 | 先生成再載入；作者實測四種 1K 材質約 2.8 秒（4 CPU 核心） |

92 KB 是用來生成材質的程式與參數大小，並非最後輸出的貼圖大小。生成時間、GPU 記憶體及渲染效能仍須分別評估。

輸出的四種 PBR 貼圖：Albedo（顏色）、Normal（表面微小起伏的方向）、Roughness（反光粗糙度）、Height（高度）。

![岩石材質對比：左掃描，右生成](https://raw.githubusercontent.com/xirtus/Mapsynth/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

左：Poly Haven 掃描材質。右：MapSynth 生成材質。由上而下是同光源渲染、Albedo 和 Normal。近看右側裂紋較規律，真實風化細節仍有差距。 [原圖](https://github.com/xirtus/Mapsynth/blob/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

## 我的學習心得

這個方法很適合研究街景中重複出現的鋪面、磚牆和背景材質。可以用真實照片設定顏色與尺寸，用不同種子生成變化，再預先烘成貼圖。招牌、特殊污漬與可辨識的實景細節仍保留原照。驗收時同時看近景、遠景、重複接縫、檔案大小和實際渲染效能。
