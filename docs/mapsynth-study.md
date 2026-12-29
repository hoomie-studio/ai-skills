# MapSynth：用數學生成 PBR 材質

[原影片｜Root Cause](https://www.instagram.com/reel/Dhf_yG9h2_g/) · [MapSynth 官方專案](https://github.com/xirtus/Mapsynth)

![石牆材質：生成細節不能當作真實測量](assets/study-20-dialogue-v4.png)

![石牆照片放大與程序材質生成](assets/study-20-technical-v4.png)

用照片重建一棟建築時，遠看石牆很真實，走近後卻看不清磚縫。牆面的照片只有固定像素，再放大也不會出現沒拍到的細節。Andreas Xirtus 開發的 MapSynth（MPL-2.0）提供另一種做法：把岩石裂縫、風化與碎石的生成規則寫成程式，再依需要輸出不同解析度的材質。

想像有十面相似的石牆。掃描材質要儲存照片，程序式材質則儲存生成規則，用不同隨機種子產生不同表面。輸出的 PBR 貼圖讓模型在光照下有細節：Albedo 是顏色、Normal 記錄微小凹凸方向、Roughness 控制反光粗糙程度、Height 表示相對高度。

## 看懂掃描與生成材質的比較圖

原圖由上而下展示同一材質的三種資訊：第一排是打光後的外觀；第二排 Albedo 是把光影拿掉後的顏色；第三排 Normal 的紫藍色記錄表面凹凸方向，供渲染器計算光影。左右比較的是掃描與生成，生成側裂縫較規律。

![岩石材質對比：左掃描，右程序生成](https://raw.githubusercontent.com/xirtus/Mapsynth/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

左：Poly Haven 掃描材質。右：MapSynth 生成材質。由上而下是同光源渲染、Albedo 和 Normal。近看右側裂紋較規律，真實風化細節仍有差距。 [原圖](https://github.com/xirtus/Mapsynth/blob/8b407c5f54c63415d3c180255ff3d35b8b10f9b9/docs/reports/matsynth/ab_rock_face.jpg)

## 儲存空間與生成成本

| 項目 | 掃描貼圖 | MapSynth |
| --- | --- | --- |
| 儲存內容 | 四種 1K 掃描 JPEG，11 MB | Rust 程式與擬合曲線，92 KB |
| 解析度 | 固定在原始像素 | 可依需求重新生成，支援平鋪 |
| 取得材質 | 讀取現有貼圖 | 先生成再載入；作者實測四種 1K 材質約 2.8 秒（4 CPU 核心） |

作者比較四種 1K 掃描材質（11 MB）與生成程式及參數（92 KB）。92 KB 只代表程式與參數的儲存量；實際貼圖生成後仍占用記憶體，並需要運算時間。

## 學習心得

例如西昌街有十面相似的磚牆，可以共用一組生成規則，調整顏色與隨機種子，避免每面牆看起來完全相同。若要保存某棟建築實際的裂縫與招牌，仍需原始照片。
