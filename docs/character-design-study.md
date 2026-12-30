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


## AI 3D 工作室：從建模到視覺驗收

[Movez｜GPT-6.3 Astra 3D 工作室](https://movez.substack.com/p/gpt-63-astra-how-to-build-a-realistic) · [公開工程](https://github.com/0xCodez/astra-3d-studio) · [互動示範](https://0xcodez.github.io/astra-3d-studio/)

- Blender／Python 或已授權的專業工具負責人體、材質、綁定與渲染；Three.js 接收可播放的 GLB／glTF。複雜資產先評估合適的可重用基底及授權，避免從基本方塊硬拼人體。
- 將幾何、材質、燈光、動畫和驗收拆成清楚的責任與檔案，先固定尺寸、座標、相機與時間，再做組合；具條件時由獨立評審檢視最關鍵的幀。
- 先建立可重複的對照工具，同一幀輸出成品、灰模與線框，對照實際參考。每次修正後重新渲染，以可見結果判斷是否變好，而非只檢查程式成功。
- Movez 的公開工程含材料、光線、布料和物理研究，以及固定時間的畫面擷取；目前未見清楚的整體重用授權，採其工作思路與檢核方式，不直接複製工程。

## 人物建模驗收表

參考使用者提供的 Claude Opus 5.6 Blender Python 人物建模經驗。案例中的髮量、睫毛數或渲染時間不是普遍標準；以實際參考、量測和可見結果決定。

|階段|實際做法|檢核方式|
|---|---|---|
|參考與比例|以正、側、45°、背面及臉／手特寫量測；以瞳距或已知身高歸一，先定母版。|同角度、同尺度、同裁切並排；記錄眼距、嘴寬、腰寬及比例偏差。|
|灰模與骨相|連續曲面塑造顴骨、下顎、眼窩、鼻唇；先處理頭身、肩、胸腔、骨盆與四肢。|中性光的正側背與 45°；縮小看輪廓，未通過前不進材質。|
|五官與氣質|眼瞼有厚度並貼合眼球；睫毛分簇、鼻底自然轉折、嘴角與眼神保持清冷專注。|放大檢查眼距、眼角斜度、鼻孔、嘴寬、下顎；避免黑線貼片及硬轉折。|
|皮膚與光線|用皮膚色差、Normal、Roughness、SSS 表現細節；明暗交給光照，不把鼻側眼下陰影畫入貼圖。|中性白光與側上方主光分別渲染，檢查是否太白、平面、髒或塑膠。|
|頭髮與手|先大束、細束、碎髮，髮梢變細；手指定位關節再連續蒙皮，自然不同角度彎曲。|側面檢查髮絲走向、髮際線與手指關節；動作前後檢查穿插、爪狀手。|
|服裝與配件|分層、厚度、包邊和間隙；透過粗糙度差異呈現織紋，金屬有倒角與凹槽。|靜姿與極端姿態檢查碰撞；需要時以射線與三角面求交定位可見穿插。|
|固定畫面迭代|固定相機、裁切、時刻、燈光及隨機種子，一輪只調目標變數；局部渲染，變差可回退。|同幀 Final／Clay／Wireframe、局部放大與窄螢幕；每輪列三個最大差距，修後重新驗證。|
|骨架與動畫|外觀通過後再驗收骨架、蒙皮、服裝運動；檢查起點、關鍵姿態及收尾。|前後循環姿態與速度一致，腳底接地、肢體不穿插；實際網頁播放測試。|

## 將美感回饋變成修正項目

- 像人偶：眼瞼厚度、皮膚均勻、五官曲面轉折、手部與關節。
- 不像參考：眼距、眼角、嘴寬、顎線與頭身比例，先找三處最大差異。
- 太白／太平／太髒：環境光、主光、貼圖內陰影、皮膚色差。
- 塑膠感：粗糙度、高光大小與材質分層。

每個階段保留參考與實際渲染對照；幾何和外型達到要求後才進入動作與公開展示。數值檢查是輔助，不能取代畫面判斷。
