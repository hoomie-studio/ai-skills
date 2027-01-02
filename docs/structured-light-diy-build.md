# DIY 桌上型結構光 3D 掃描器 V1｜採購與組裝操作說明

2027-01-02

## 可行性結論
適合第一階段掃描約 10–30 cm 的公仔、模型、雕塑或零件，量測三維表面，輸出 PLY 點雲並重建可編輯的網格模型。用一台普通 HDMI 投影機、一台 USB 相機就能建立固定式掃描原型，不需焊接、不需 Arduino。作者公開的實作已證明此架構可用，下面的指定消費級投影機及相機組合尚未實體驗證；須通過購前/到貨驗收門檻才算完成。

5 cm 以下小公仔、亮面金屬、透明物件或工業級小於 0.1 mm 精度不是 V1 的保證用途。若最重視 2–5 cm 微小物件，應改選可在 20–35 cm 對焦、原生 1080p 以上的小光機與近拍鏡頭，須另核成本和光學規格；不應用數位縮放假裝提高解析度。

## 1. 原始案例和軟體

- [SLStudio 原始專案](https://github.com/jakobwilm/slstudio)（GPLv3）：單相機＋投影機，有幾何校正、條紋相移、掃描與 PLY/PCD。官方提供 [Apple Silicon Mac 及 Windows 的 v2.0beta6 預發行版](https://github.com/jakobwilm/slstudio/releases)，實體硬體相容性仍需確認。以 GUI 的 PhaseShift 為實作主線。
- [3DScanner-GrayCode](https://github.com/guillaume-charron/3DScanner-GrayCode)：另一套教育用途單相機＋投影機實作，Python/OpenCV，MIT 專案及其他原作者授權限制需遵守。可參考 ChArUco 校正、Gray Code 影像取像與三角交會。
- [ETH Zürich SL Sensor](https://github.com/ethz-asl/sl_sensor)：可升級研究級專案，有 CAD 與接線參考，需額外硬體同步與相機，V1 不採購。

![原作者投影校正照片](assets/study-53-calibration.jpg)

圖：Guillaume Charron 的 3DScanner-GrayCode 原始校正照片（ChArUco 與投影圓點）。

![原作者 SLStudio 實際點雲介面](assets/study-53-slstudio.jpg)

圖：SLStudio 專案原始示例，使用 LightCrafter 與其他相機架構取得頭骨點雲，非下列民用零件的實測。

## 2. 採購清單（NT$5,000 內的規劃）

| 元件 | 型號／規格 | 數量 | 查得金額 | 通路 |
|---|---|---:|---:|---|
| 投影機 | Bongcom BS5(SE)，原生 1280×720、HDMI 2.0、手動對焦、投射比 0.9:1，最短標示 0.7m | 1 | 1,999 | [PChome](https://24h.pchome.com.tw/prod/DPAE6Z-A900KB6KZ)；[規格](https://www.ovotv.com/zh-tw/product/details/BS5-SE) |
| USB 相機 | 圓剛 PW310P，1920×1080@30fps，7 cm 到無限遠對焦，1/4 吋螺孔，附 USB-A 線 | 1 | 1,290 | [PChome](https://24h.pchome.com.tw/prod/DCAS2V-A900B4X8D)；[原廠](https://www.avermedia.com/ap/product-detail/PW310P) |
| 相機腳架 | Ulanzi MT-08，1/4 吋螺牙，15–27.5 cm | 1 | 399 | [PChome](https://24h.pchome.com.tw/prod/DGCR3B-A900HG77F) |
| MacBook 擴充座 | PX 大通 C5-30，USB-C 主機、HDMI、3×USB-A | 1 | 390 | [PChome](https://24h.pchome.com.tw/prod/DCAD8M-A900J1UZY) |
| HDMI 線 | POLYWELL 1.4 公對公 2m | 1 | 139 | [PChome](https://24h.pchome.com.tw/prod/DCACXU-A900AXUNX) |
| 校正板 | A2/實際尺寸可量測的印刷紙、平整硬板 | 1 | 預留 200 | 影印店；[SLStudio 官方校正圖](https://github.com/jakobwilm/slstudio/blob/master/circles_calibration_pattern.pdf) |
| 固定及轉盤 | 現有穩固桌面或底板、止滑墊、美紋紙、紙板手動轉盤、角度刻度、直尺；小物可用現有書本墊高相機 | 1組 | 預留 250 | 文具、五金；已有可不買 |

商品小計：NT$4,217，含預留校正板及固定材料 NT$4,667；剩餘 NT$333 為運費/差價緩衝。網購商品頁報價非最終付款總額，尚未購買或確認送達地址；若結帳超出 5,000，先復用 HDMI 線或 Hub，不提高上限。已有相同功能的 Hub、線材、腳架勿重複買。蝦皮查到同款，但實際商品頁異常，改列 PChome 備用可核對連結；請在購買前重新確認存貨、價格與試用條件。

不需採買：樹莓派、步進馬達、雷射、LiDAR、電池、頻譜感測器、3D 印表機及商業掃描軟體。用現成 Mac 或 Windows 電腦；後續才整合轉盤自動化。

### 購前相容檢查（一定先看）
1. 投影機必須可關閉自動梯形、畫面自動縮放/動態對比等，或確保固定且可校正的無變動模式。原廠有手動對焦、手動水平校正，但尚未核實這一型號自動垂直校正能否關閉。請實機展示或賣家確認；若不能固定投影幾何，不選這台。
2. PW310P 原廠提供 [關閉自動對焦](https://www.avermedia.com/support/faq/awr7JA65-OZ29wvxL) 操作及 [曝光/白平衡控制說明](https://storage.avermedia.com/web_release_www/PW310P/PW310P_Users_Guide_2021.03.12.pdf)。實際檢查 Mac / Windows 版本在 SLStudio/OpenCV 取像時仍維持曝光、焦距和白平衡，必要時用 Windows 進行。失敗時應調整相機型號，不盲目購買。
3. 以 0.7m、1:0.9 投射計算，畫面寬約 0.78m。10 cm 物件只有約 165 個投影像素橫跨；30 cm 約 494 個。相移法可估子像素對應，但實際精度受鏡頭、投影模糊、遮蔽和校正限制。不要用理想值宣稱達到工業級。
4. 本次為有條件可行。商用零件沒有接觸式觸發同步端，採慢速軟體觸發。計畫不需要購買高價工業相機或硬體觸發器。

## 3. 組裝圖與步驟

![提案的硬體相對位置、連線及掃描重建流程](assets/study-53-assembly.svg)

1. 清出約 1 × 0.6 m 穩固桌面，投影機距物件中心 0.7–0.9m，勿遮住散熱孔，使用原本電源。
2. 相機以 1/4 吋螺絲鎖上桌上型腳架；相機與投影機鏡頭中心水平距離先約 20–25 cm。兩者都看向物件中心，鏡頭高度先約 15–25 cm，實際依物件大小修正。腳架、底座均需固定；在桌上用膠帶標位置。
3. 用 USB-C Hub 的 USB-A 孔接相機，再將 Hub 的 HDMI 用雙公線接投影機；投影機另接原廠供電。Hub 用 Mac 的 USB-C。Windows 有 USB-A 與 HDMI 則可直接接，無須 Hub。
4. 物件放在有刻度的手動轉盤上（紙板與低高度穩定旋轉底座即可）。先用消光白色杯子、素模或有實測尺寸的方塊。
5. 兩者固定後手動對焦，關閉防手震、銳化、美顏、降噪、HDR 等動態影像處理；固定環境光，不直視投影光，不用雷射。
6. Mac 的顯示設定選延伸桌面（非鏡像）；投影輸入設原生 1280×720、縮放固定，測白底棋盤縱橫線是否清楚。相機允許相機權限，確認 1920×1080 的實際影像模式。

## 4. 開機與操作說明

**電腦先驗收（到貨前也可做）**
- 下載 [SLStudio v2.0beta6](https://github.com/jakobwilm/slstudio/releases) Apple Silicon DMG 或 Windows ZIP，按官方指示解壓或安裝。版本為 Beta；只使用可信的 GitHub 來源、比對官方 SHA-256。若需 macOS 授權相機或安全提示，使用者親自確認，不停用整機安全功能。
- 下載官方 [example_data](https://github.com/jakobwilm/slstudio/tree/master/example_data)，用 Scan → Load Sequence 走一次；使用範例內配套標定，只用於該範例，不移植至新機器。
- View → Settings：Camera Driver 選 OpenCV webcam、選 PW310P，使用固定解析度。測曝光、白平衡、對焦能否鎖住。Projector 選桌面投影（非 LightCrafter）；軟體觸發，先以 settle time 500 ms / discard frames 3 作保守起始值。這是待實測參數，不是假設這台投影機的固定延遲。

**幾何校正**
1. 上述 [官方圓點校正板 PDF](https://github.com/jakobwilm/slstudio/blob/master/circles_calibration_pattern.pdf) 原始頁面 400×300 mm。用 A2 紙、平整硬板，100% 尺寸印出；若縮印必須以直尺量圓心實際間距並輸入，不可直接沿用原 PDF 標示。也可用軟體支援的其他已知間距平板。
2. Calibration → Geometric Calibration，選與實際標靶相符的型式（對稱圓點或棋盤）；輸入以 mm 計量的實際點間距。
3. 將板子置於目標深度附近，前後、左右、不同斜角，先收集 12–20 個良好姿態。每次將校正板穩穩固定，避免捕獲期間移動或遮蔽。
4. 驗收相機、投影機和 stereo RMS 及影像覆蓋；V1 建議初始目標各 RMS <1 px，之後另測未參與校正的量測板。輸出 calibration.xml，檔案與解析度、實測點距、基線等記錄一起保存。
5. PhaseShift 另做 Calibration → Intensity Calibration，光源/鏡頭固定，使用無反光白板，依官方檢查強度單調、無過曝，應用曲線。不合格先降低曝光或增加等待時間。移動相機/投影機、改焦距、尺寸或畫面縮放後必須重校。

**第一次掃描**
1. 選 PhaseShift（相移條紋）；以官方 2×3 三步相移預設起步。若要用傳統 Gray Code 的稠密逐像素對應，改使用 [3DScanner-GrayCode](https://github.com/guillaume-charron/3DScanner-GrayCode) 的四個階段：calibrate_camera、calibrate_projcam、capture_decode、triangulate。注意 SLStudio 自身 Gray code 產生邊界稀疏點雲，非同一個稠密實作。
2. 選 Single sequence，放好靜止的 10–15 cm 消光物件後 Scan → Start Scan，等所有曝光完成；記錄結果、有效點覆蓋及無效陰影區。
3. 匯出 view_000.ply。固定相機投影機位置不動；物件每次只轉 30° 或 45°，每次轉完停止再掃，輸出 view_030.ply 等，8–12 個方向。上下側面再掃必要角度。移動設備則需要重新校正並記錄。
4. 用 [CloudCompare](https://www.cloudcompare.org/) 裁掉桌面/背景，使用共同特徵或固定在轉台上會一起旋轉的標記作粗略配準，再用 ICP 微調；不得假定轉盤角度就是精確變換。確認重疊區吻合及尺寸一致。
5. 匯入合併點雲到可用的開源重建工具（例如 CloudCompare 作點雲處理、MeshLab 的表面重建），保留原始點雲，建立網格 PLY/OBJ。檢查孔洞和法向，避免為了美觀填補沒有觀測到的幾何。Blender 匯入網格，另以白光照片製作顏色貼圖。

## 5. 已完成的數值驗證與尚未驗證

![模擬球體掃描及3D誤差統計](assets/study-53-simulation.png)

用獨立的 Python/NumPy 程式，在理想已知校正的相機-投影機模型中模擬 150 mm 球體、0.70 m 深度、0.20 m 基線；1280×720 投影與 1920×1080 相機（每 3 像素取樣），灰碼正反碼和黑白參考共 44 張的採集原理。加入小幅亮度噪聲、整數投影像素量化後：
- 解碼正確率 100%，8,549 個正面有效三維點。
- 平均 3D 誤差 0.452 mm，P95 0.863 mm，最大 1.024 mm。
- 這是模擬且假設理想已知校正，並不是本 BOM 的量測精度；真實鏡頭、時序、環境光、遮蔽與塗面仍需驗收。
- [程式下載](graycode-selftest.py)：python -m pip install numpy；python graycode-selftest.py --out scan-test-output 會輸出 PLY 和誤差資料。[模擬點雲](structured-light-synthetic-sphere.ply) 可直接用 CloudCompare 開啟。

### 實體通過規則（尚未執行）
| 關卡 | 通過標準 |
|---|---|
| G1 光學與連線 | 原生 720p 圖樣穩定清楚、相機 1080p 鎖定，黑白輸出有足夠亮度反差，沒有畫面跳動 |
| G2 校正 | 良好分布的多姿態、RMS 初始目標 <1 px，已知長度標尺做獨立確認 |
| G3 單面 | 方塊或平板可輸出 PLY，重建平面初始目標 RMS ≤2 mm，已知 100mm 外形長度初始誤差 ≤2 mm；如不達標記錄實際值與重試 |
| G4 多角度 | 至少 8 次掃描、共同區域可配準；沒有明顯重影和雙層表面；提供點雲、網格、缺失區域及不同方向截圖 |
| G5 成品 | 輸出可用 PLY/OBJ、校正檔、原始掃描、逐次測量及失敗記錄。未通過前，不以合成測試冒充掃描硬體成功 |

## 6. 給後續 AI Agent 的任務
先將本文件的 BOM、商品型號、圖片、接頭、原廠規格作交叉核對。兩項相容性待實機驗證先向使用者說明。取得購前確認和預算後才建立正式採購清單。人類負責組裝、拍照上傳與操作安全；AI 負責軟體、校正測試、測量、配準、點雲到網格、自動化改良與結果圖。每一階段以真實輸入、輸出和可量化門檻驗收；保留不確定的區域，不虛構掃描結果。


## 掃描實作流程圖

![桌面結構光掃描器建議實作流程：固定設備、相機與投影機校正、分角度掃描、點雲配準與網格輸出；示意圖，非硬體實測。](assets/study-53-workflow-illustrated.png)

桌面結構光掃描器建議實作流程：固定設備、相機與投影機校正、分角度掃描、點雲配準與網格輸出；示意圖，非硬體實測。
