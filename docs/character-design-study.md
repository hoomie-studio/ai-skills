# 賽博龐克人物的建模美學

[Lightweaverart｜Datura](https://www.instagram.com/reel/DhbPXIfNFAi/)

![藍髮、刺青與皮膚高光](assets/reference-32-character-blue.jpg)

![白髮、金屬面罩與紅色背景光](assets/reference-32-character-mask.jpg)

Lightweaverart 的《Datura – Ultra Cyberpunk》以人物特寫呈現賽博龐克造型。鏡頭中的女性角色有明確的顏面輪廓、眼妝、刺青、金屬穿孔與分束髮絲。冷藍色光搭配少量螢光綠或紅，讓金屬飾件與皮膚的高光形成對比。Instagram 將影片標為 AI content，作者未公開網格或建模流程，因此適合研究美術與造型，不宜把影片當成已完成的三維模型。

## 人物的美感從哪裡來？

![同一角色的形體、皮膚、造型與光線四階段對照](assets/study-32-character-lookdev.png)

先看大形，再看細節。頭部的顴骨、下顎、眼窩決定臉的輪廓，身體則看頭、胸腔、骨盆和四肢的比例，以及姿勢是否自然。髮型、刺青和飾件要順著這些體積設計。影片中細小高光與暗部的對比值得學習，但如果皮膚、金屬、頭髮都使用同樣強烈的反光，人物就容易像塑膠。

| 重點 | 觀察項目 |
|---|---|
| 形體 | 顱骨、顴骨、下顎、胸腔、骨盆、四肢比例 |
| 材質 | 皮膚色差、毛孔、SSS、Normal、Roughness |
| 造型 | 髮束、刺青、金屬飾件、服裝剪裁 |
| 光線 | 冷色輪廓光、局部暖／亮色點綴、暗背景 |
| 鏡頭 | 一致的五官比例、特寫、側臉與景深 |

## 學習資源

- [Anatomy for Sculptors：人體與頭部](https://anatomy4sculptors.com/blog/the-elements-of-art-form/)：從骨骼、肌肉、脂肪到人體表面體積；先用簡單形體理解比例。
- [Proko：人像基礎](https://www.proko.com/course/portrait-drawing-fundamentals)：五官、各角度頭型與頭髮體積的觀察練習；部分免費影片。
- [MakeHuman／MPFB](https://github.com/makehumancommunity)：開源參數式人體基礎，可匯入 Blender 再細修。
- [Blender：Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html)：皮膚次表面散射、粗糙度、金屬度及法線貼圖的材質控制。
- [MetaHuman：角色材質設計](https://dev.epicgames.com/documentation/metahuman/metahuman-stylized-character-texture-and-material-editing)：調整皮膚、眼睛、頭髮與風格化貼圖，保留可動角色的結構。
- [PIFuHD（CVPR 2020）](https://shunsukesaito.github.io/PIFuHD/)：單張穿衣人物影像推估三維表面；背面和遮蔽部位屬推估，仍需修整與驗證。
- [Unreal Engine：場景打光](https://dev.epicgames.com/documentation/unreal-engine/artist-02-light-a-scene)：控制光源位置、亮度、陰影與色溫。

## 應用方式

我會先以同一位原創角色製作四個版本：灰模、皮膚材質、造型配件、電影光照。灰模用正面、側面和 45° 檢查輪廓，固定模型後才調材料；再用中性白光和冷色霓虹分別檢核，觀察在兩種光線下是否仍保有自然的五官與皮膚。若要做可旋轉、可動畫的 3D 人物，還需要確認眼口拓撲、骨架權重及動作時的變形，不能只看一張好看的渲染圖。

## 同系列人物外型參考

[Lightweaverart｜Datura 人物外型](https://www.instagram.com/reel/DhGT6xQt_Hh/)：黑髮齊瀏海、眼妝、面部比例與刺青；對照銀髮造型、瞳色與皮膚反光。 同為 AI 標記影片，不能據此判斷實際模型拓撲。


## 其他人物建模參考

[弎水（@vastxie）｜人物建模參考](https://x.com/vastxie/status/2135561185093460075)：人物建模參考，原貼內容尚未核實。
