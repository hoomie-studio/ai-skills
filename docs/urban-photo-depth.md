# 都市照片質感與即時貼圖光影

## 背景
音樂舞台想呈現一個普通都市夜晚中，讓人願意停下來聽歌的空間。使用者肯定第一張青白螢光燈廊道的質感，後續水彩街景則被指出一眼有 AI 感。因此改以紀實環境攝影為美術方向；背景可以是都市街區、廢棄建築或能望見城市的角落。

## 原圖分析
| 項目 | 為什麼有效 |
|---|---|
| 光源 | 一盞青白螢光燈照著水泥，遠處只有很小的暖黃燈。色溫差來自實際光源。 |
| 材質 | 潮濕水泥、管線鏽蝕、地面水漬細而自然；表面不覆蓋一致的紋理。 |
| 構圖 | 近處牆面與管線、遠處入口有深度；日常物件有用途，沒有展示式堆砌。 |
| 明暗 | 暗部有層次，亮處集中在燈附近；沒有整體高對比描線或人工發光。 |
| 取捨 | 影像像散步中偶然拍下的場景，無人也有使用痕跡。 |

## 固定提示詞
> Candid nighttime environmental photograph of an ordinary lived-in East Asian urban space, seen from a neglected concrete building or utility passage. Realistic perspective, plausible construction, naturally worn matte surfaces, subtle damp texture and honest imperfections. Existing practical cyan-white fluorescent light, one distant warm tungsten light, realistic falloff and reflections on wet ground; low saturation, natural shadow detail, selective clarity. Unposed documentary photography, no artificial cinematic exaggeration, no neon overload, no fake lettering, no excess props, no illustration or CGI polish. Full-bleed wide landscape, no people, no interface.

場景可以更換為「台灣老公寓屋頂與都市天際線」「廢棄建築內向街區望出」「香港街面後巷」。固定畫法、曝光和材質；只更換構圖及場景。

## 貼圖流程
| 貼圖 | 功能 |
|---|---|
| Color / diffuse | 原始色彩（若只有照片，仍含原始烘焙光，不能稱為純反照率） |
| Depth | 相對遠近，近物亮、遠物暗，控制視差與遮擋 |
| Normal | 每個像素向著哪個方向，控制即時打光 |
| Roughness / emissive masks | 不同表面反光的程度；實際燈具及周圍光區分開 |
| WebGL shader | 同一組 UV 對齊取樣，迭代反推像素以降低深度交界撕裂；依光線與法線夾角計算照明 |

流程：先選照片，再用人工分區或單張深度模型估計深度；將深度梯度轉成法線，校正材質及光源遮罩，最後以 WebGL 全螢幕繪製，不走三維幾何重建。原圖及貼圖保持相同寬高比、像素位置一致。若使用單張圖，遮擋後方的真實景物不可知，拖曳幅度要適度。

## 驗收
1. 先用原圖與生成圖並排，看光照方向、材質及透視合理性，不以生成器的名稱代替判斷。
2. 用同一固定提示詞換兩種場景，保留失敗原因。
3. 近處與遠處移動幅度不同、深度交界不出現明顯裂縫。
4. 滑鼠打光隨表面方向與遠近改變；不同燈具依音樂分頻起伏，而非整幅畫閃爍。
5. 實測手機與桌面滿版、音樂切換、播放、暫停、拖曳；尊重減少動態效果設定。

## 參考
- [Codrops — Fake 3D Image Effect with WebGL](https://tympanus.net/codrops/2019/02/20/how-to-create-a-fake-3d-image-effect-with-webgl/)：從對齊深度圖進行視差。
- [3D parallax from one photo](https://dev.to/sss_ec8db2b6aa43a4e969595/3d-parallax-from-one-photo-and-a-depth-map-in-one-webgl-fragment-shader-n19)：反解來源像素、阻尼迭代與邊界裁切。
- [Codrops — Relighting Images with Depth Maps and Three.js](https://tympanus.net/codrops/2026/08/19/relighting-images-with-depth-maps-and-three-js/)：深度梯度轉法線與深度遮擋採樣。
- [Unicorn Studio — Image Depth & Relighting](https://www.unicorn.studio/docs/image-depth-relighting/)：對齊深度、法線、色彩與材質控制。
- [LearnOpenGL — Deferred Shading](https://learnopengl.com/advanced-lighting/deferred-shading)：借用 G-buffer 的位置、顏色、法線與材質分工，不使用真正幾何通道。
- 使用者提供的 [RareSites Relight a Photo](https://www.raresites.app/tutorials/webgl-lighting-depth-map-cursor-shadows) 本次未讀取成功；上述 Codrops relighting 一文可直接驗證其同類方法。


## 音樂舞台的實作案例

![都市夜景](assets/night-city-color.jpg)

將第一張廊道的材質與配色延伸成可俯看都市的廢棄樓層。保留一盞冷白螢光燈與遠處的暖黃小燈。此版以人工相對深度分區、深度梯度與局部亮度細節估算法線，另定義地面反光程度以及三組實際光源遮罩。WebGL 取樣均使用同一組來源像素位置，並以十二次阻尼反推取樣點及六次深度遮擋採樣。貼圖僅代表估算材質及相對遠近，不是真實三維量測。

[深度貼圖](assets/night-city-depth.png) · [法線貼圖](assets/night-city-normal.png) · [材質遮罩](assets/night-city-material.png) · [音樂舞台](index.html#music-player)


### 相容方案
若瀏覽器無 WebGL，Canvas2D 以同樣對齊貼圖做反向位移、法線照明與深度遮擋採樣；降低渲染解析度與更新頻率，而非把整張圖平移冒充深度。WebGL 裝置仍採 GPU 渲染。


## Mochi 的 Rave 參考及新規則
[場景與貼圖示範](https://muse.ai/s/rave-shi-chai-chang-jing-can-kao-xvp6xcxjuxvxtiqv/e-wb-Y2ZxB5NczJ1XfhLu1cw-nsWvV-qw6cfnbWTGQk)。參考的場景縮圖可見左側近柱、右側音響、局部紅警示燈與少量生活物件；示範瀏覽器不支援 WebGL，未直接觀看其動態效果。採其可核對的貼圖規格而非複製美術圖。

- 美術：不對稱構圖，少量音響和有用途的物品，局部紅色、避免整體染色；不加入頻譜柱。
- 單張色彩圖拆分近似反照率、相對深度、估算表面法線；三張圖同為 1920×1080，對齊來源像素。前景柱另存透明貼圖，原遮擋區用鄰近背景補出供小幅移動使用。
- 深度值：前景柱 0.995、喇叭 0.74、遠處城市建築 0.23、近地面約 0.81。均是相對估值，不是實際距離。
- depth 平滑約 2.4px，cover 1.08；限制位移並在深度突變處減少位移。前景柱不使用背景深度，獨立位移是背景向量的 2.2 倍。
- 法線用於紅燈點光源與滑鼠打光；音樂控制紅燈局部強度變動不超過約 20%。手機陀螺儀需使用者點擊授權。
- Albedo 本次是單張照片近似去光，保有部分原始光影，不宣稱等同測量得到的反照率。

[場景](assets/rave-room.jpg) · [Albedo](assets/rave-albedo.jpg) · [Depth](assets/rave-depth.png) · [Normal](assets/rave-normal.png) · [前景柱](assets/rave-pillar.png)

補充：不同螢幕比例自適應 cover 倍率（1.035–1.08），確保主要光源與近柱盡量保留，同時維持防露邊的安全位移幅度。
