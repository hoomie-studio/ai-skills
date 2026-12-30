# 收藏與參考

公開參考連結，依主題分類。每筆保留原始網址、簡短用途和描述。私人紀錄不放在公開檔案。

## 研究方向
- [#研究｜非 RTK 空拍正射圖](https://www.threads.com/@vinoisme/post/DhiCwVKmekq)：作者使用 DJI Mini 5 Pro 的 64 張道路空拍照片，搭配實測地面控制點、地形高差校正及街廓輔助對位，輸出 TWD97 GeoTIFF；尚未公布獨立檢核精度。[學習心得](research-non-rtk-orthomosaic.md)
  - 研究問題：AI 特徵匹配（例如 SuperPoint + LightGlue）搭配少量地面控制點，能否降低非 RTK 空拍正射圖變形與測量成本？
  - [道路控制點數量與配置（2020）](https://doi.org/10.3390/rs12152447)：2.1 km 道路，9–11 點交錯布設，平面 RMSE 約 2.8–2.9 cm，垂直約 5.5–5.7 cm。結果限於該研究案例。
  - [低成本 Mini 3 與 RTK 機型比較（2025）](https://ojs.sites.ufsc.br/index.php/fig/article/view/8830)：兩種工作流定位 RMS 11.02 cm、4.09 cm；各自搭配地面控制點、RTK。
  - [深度學習即時正射圖生成（2025）](https://ieeexplore.ieee.org/abstract/document/11126873)：學習式影像特徵、SLAM 相機姿態估計與即時正射拼接。
  - [Cloud Control 攝影測量（2024）](https://isprs-annals.copernicus.org/articles/X-1-2024/191/2024/)：匹配新舊影像轉移控制點，供重複測圖參考。
  - [OpenDroneMap：地面控制點](https://docs.opendronemap.org/gcp/)：GCP 檔案格式及開源處理工具。
  - 初步實驗：固定同一組空拍原始照片、相機模型與飛行條件，比較傳統特徵與 AI 特徵在不同 GCP 數量和分布下的結果；以獨立檢核點計算平面／高程 RMSE，並紀錄拼接變形、算圖時間及外業成本。
- [#研究｜Generative Fill 與點雲補洞](https://www.instagram.com/reel/Dgkb3izBPHk/)：新視角下的遮蔽區域補全、影像生成與攝影測量幾何一致性；生成區域需區分推測與實際量測，原影片未揭露具體演算法。[學習心得](research-generative-fill.md)

## 建模技術
- [MetaCloth｜布料與人體雙向物理回饋](https://www.threads.com/@kocpc/post/Dhh1-U2ilUI)：同一動作比較關閉與開啟布料力回饋，觀察衣領變形與垂直位移曲線。[原作者示範](https://x.com/MENGYIZHANG10/status/2137807935019598166)。
- [STEP：空拍影片重建 3D](https://step.archi/drone/)：攝影測量、公開建築模型、相機投影和同視角驗收。[學習心得](drone-reconstruction-study.md)。
- [MapSynth 程序式 PBR 材質](https://www.instagram.com/reel/Dhf_yG9h2_g/)：模擬岩石裂縫與風化、樹皮及地表生成，再烘成貼圖。[學習心得](mapsynth-study.md)。
- [街景寫實化：材質與實例化](https://www.instagram.com/reel/Dha7VQXqbCS/)：參考幾何實例化、PBR 材質、環境光與自然調色。用於街景建模與渲染驗收。

## 設計靈感
- [Movez｜GPT-6.3 Astra 3D 工作室](https://movez.substack.com/p/gpt-63-astra-how-to-build-a-realistic)：Blender／Three.js 分工、固定時刻的灰模與線框比較、角色資產及迭代驗收。[公開工程](https://github.com/0xCodez/astra-3d-studio)｜[人物建模驗收表](character-design-study.md)
- [弎水（@vastxie）｜人物建模參考](https://x.com/vastxie/status/2135561185093460075)：人物建模參考，原貼內容尚未核實。[人物美學筆記](character-design-study.md)
- [Lightweaverart｜Datura 人物外型](https://www.instagram.com/reel/DhGT6xQt_Hh/)：黑髮齊瀏海、眼妝、面部比例與刺青；對照銀髮造型、瞳色與皮膚反光。[人物美學筆記](character-design-study.md)
- [Lightweaverart｜賽博龐克人物造型](https://www.instagram.com/reel/DhbPXIfNFAi/)：角色截圖、形體、皮膚、刺青、金屬飾件與電影光照。[人體建模美學](character-design-study.md)
- [Manul｜漫畫式 PDF 閱讀介面](https://www.threads.com/@bysunapp/post/Dhe-k0wDMIO)：封面書庫、卡片式選書、進度百分比及全頁閱讀；[PDF 閱讀規則](personal-learning.md#pdf-閱讀介面)。
- [電影海報｜深夜供養 Midnight Snack](https://www.instagram.com/reel/DgiJdaBMr7u/)：Mor0hcy_ 的王家衛風電影海報，逐幀分析主圖、書法標題、非對稱分割、色彩與顆粒；[設計分析與通用規則](figures.md#電影海報設計案例深夜供養midnight-snack)。
- [日系影片視覺與剪輯](https://www.instagram.com/reel/DgsYivQy-IW/)：參考不對稱構圖、克制文字、攝影觀點和自然轉場。
- [WebsiteOS 復古說明文件介面](http://help.websiteos.com/websiteos/websiteos.html#example_of_a_simple_html_page.htm)：參考左側目錄、書本與文件圖示、灰色立體按鈕以及白底閱讀區。

## 元件與技術
- [Wallpaper Engine｜動態桌布](https://www.instagram.com/reel/DfZkkapTlmk/)：Windows 動態桌布與 Steam Workshop 資源；官方不支援 macOS。 [Steam 官方頁面](https://store.steampowered.com/app/431960/Wallpaper_Engine/)。
- [GOV.TW Accordion](https://govtw.vercel.app/components/accordion.html)：參考清楚、克制的折疊元件與可讀性。
- [Leaflet 地圖快速開始](https://leafletjs.com/examples-v1/quick-start/)：互動地圖、圖層、標記和圖資署名；用於美食地圖。
- [Open-Meteo 天氣資料](https://open-meteo.com/en/docs)：免金鑰非商用天氣 API；首頁即時天氣資料來源。

## AI 工作流程
- [Threads：共享任務板與 AI 管理](https://www.threads.com/share/I0Ovtl5VF)：分派任務、進度、驗收與版本紀錄的管理靈感。

- [3D Agent 虛擬辦公室](https://www.threads.com/share/J3pvnt6jx)：可走動的 3D 場景，Agent 有獨立工位、姓名與職責，螢幕顯示成果、任務名稱及完成狀態。參考第一人稱巡視與工位互動；可用 Three.js 製作原型，真實狀態另接資料源。 [學習心得](agent-office-study.md)。

## 排版案例
- [Threads：Kreate Mag 雜誌式對照](https://www.threads.com/share/FS2myu9OD)：同視角前後比較、滿版圖片、黑白反相標籤；適合建模驗收與作品展示。

## 學習圖解
- [CNN 卷積神經網路圖解｜Techy Anku](https://www.facebook.com/share/v/1QZMQikDoA/?mibextid=wwXIfr)：手寫數字辨識：上方呈現 CNN 各層特徵圖、尺寸與分類結果；下方放大單一卷積計算、濾波器權重及最大池化的數值例子。教學參考：先全貌，再展示局部如何計算。（依參考截圖整理）
