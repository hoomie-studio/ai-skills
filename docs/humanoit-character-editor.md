# Humanoit｜瀏覽器 3D 角色編輯器與 AI Agent 工作流

## 背景

[Instagram 原始介紹](https://www.instagram.com/reel/DheokMdAR27/) 展示在瀏覽器調整人物臉部、身形、表情與眼球。追溯到原始開源專案 [azakhary/humanoit](https://github.com/azakhary/humanoit)，作者為 Avetis Zakharyan。研究時讀取 README、官方說明及目前 main 分支的原始程式，package.json 版本為 1.7.0（2027-01-02）。原影片是第三方介紹，以下以官方專案為準。

[官方線上編輯器](https://humanoit.dev/) · [原始碼](https://github.com/azakhary/humanoit) · [完整操作指南](https://github.com/azakhary/humanoit/blob/main/docs/editor.md)

## 摘要

Humanoit 把身形／臉部控制、髮絲梳理、2D 裁片服裝、布料模擬、骨架及動作放進一個可編輯專案。它不是以照片直接生成完整三維人體的單一 AI 模型；核心是既有參數化人體、幾何變形、骨架權重、資料包、數值擬合和局部物理求解。瀏覽器負責呈現與操作，部分運算由本機服務 Companion 處理，AI Agent 則透過經過配對和權限限制的 MCP 工具操作。

## 技術架構與原始碼

| 模組 | 技術／原理 | 實際源碼 |
|---|---|---|
| 瀏覽器工作台 | React、Three.js (0.181.2)、Vite、three-mesh-bvh（加速空間查詢），編輯參數與即時預覽 | [package.json](https://github.com/azakhary/humanoit/blob/main/package.json)、[src/app](https://github.com/azakhary/humanoit/tree/main/src/app) |
| 參數化人體 | Morph target 將基礎網格的頂點加上加權位移，連續控制臉部及身體比例 | [morph.js](https://github.com/azakhary/humanoit/blob/main/src/character/morph.js) |
| 數值求解 | 以控制點／表面約束、骨架關節與 pose Jacobian 累積法方程，加入阻尼及正則約束，再以 Cholesky 型分解求更新量 | [fit-step.js](https://github.com/azakhary/humanoit/blob/main/src/conform/fit-step.js) |
| 頭髮 | 髮束導引線、局部梳理與刪減；編輯時保留複雜髮絲，輸出時可選角色用髮卡或不同表示 | [hair-studio](https://github.com/azakhary/humanoit/tree/main/src/hair-studio)、[hair.md](https://github.com/azakhary/humanoit/blob/main/docs/hair.md) |
| 布料 | 2D 裁片、縫合映射、固定點、材料參數、逐幀碰撞體；NeDO 原生求解器由本機服務執行 | [nedo.js](https://github.com/azakhary/humanoit/blob/main/src/clothing/nedo.js)、[garment-fit.md](https://github.com/azakhary/humanoit/blob/main/docs/garment-fit.md) |
| 骨架／輸出 | 皮膚骨架權重、表情 morph、動畫 clips；匯出 GLB/OBJ/VRM（視支援與授權） | [rig](https://github.com/azakhary/humanoit/tree/main/src/rig)、[game-engines.md](https://github.com/azakhary/humanoit/blob/main/docs/game-engines.md) |
| Companion / MCP | 本機服務、獨立的雙向配對協議；AI 工具描述、結構化參數與權限由編輯器驗證 | [browser-and-mcp.md](https://github.com/azakhary/humanoit/blob/main/docs/browser-and-mcp.md)、[automation/editor.js](https://github.com/azakhary/humanoit/blob/main/src/automation/editor.js) |

### 第一性原理：為何滑桿可以雕刻人體？

一個基礎網格頂點 p0 預先有各種變形量 Δpᵢ，滑桿給定權重 wᵢ，因此新頂點 p = p0 + Σ(wᵢ Δpᵢ)。例如鼻尖位置、肩寬與眼睛大小的控制，本質是對已定義的幾何變形進行加權。這不是直接把照片投成網格。

**已驗證的原始碼小實驗**：從公開專案讀取 morph.js，以 Node.js 執行其中的 morph 函式，餵入兩個虛構頂點與三個位移；不用下載任何角色資產。第一個頂點起始 (1, 2, 3)，第一控制增量 (2,0,0)，第二控制增量 (0,4,0)。

| 滑桿 w0 / w1 | 第一頂點結果 |
|---|---|
| 0 / 0 | (1, 2, 3) |
| 0.5 / 0 | (2, 2, 3) |
| 0.5 / 1 | (2, 6, 3) |
| 0 / 1 | (1, 6, 3) |

實際輸出符合線性加權。這只驗證底層變形函式，不是完整人體、擬合、髮絲或布料已實測。

## 角色製作 Workflow

1. **建立原型**：選定專案及合法角色包。先儲存可編輯專案，保留原始模型與形態參數。
2. **身體**：固定身高等已知尺度，再調比例與局部輪廓。如果用照片參考，準備同姿態正、側、背視圖，固定相機標定與尺度；以 References / Auto Align 和 Body Params 擬合輪廓。
3. **臉部**：Face Sculpt 中調整特徵標記及深度，再由三視角和表情測試核對；臉部相似度不能只靠正面。照片遮住的部位仍有不確定性。
4. **頭髮**：先選髮型和導引束，確認髮際線、分線及輪廓，再梳理髮束、長度、曲度和材質。區分真實髮絲預覽與輸出髮卡。
5. **衣服**：在 Clothing 建立、調整裁片、接縫、面料與固定點，先做靜態 fitting，再執行布料求解及測動作碰撞。官方目前可透過本機 NeDO 求解；不要將導入的 3D 衣服一律當作已具縫合資訊的裁片。
6. **Rig／表情**：測 idle、關節折曲、眨眼、視線、微笑。使用骨架配重及 morph 資料檢查衣物和髮絲的跟隨。
7. **輸出**：先存 .humanoit 專案；依需求匯出帶骨架 GLB、動作 GLB、靜態 OBJ、量測 CSV、PNG。匯入目標引擎後驗證材質、形態及動作。不支援的皮膚散射、眼睛及髮絲光照效果需重建材質，不假稱預覽等於輸出。

### 人體參考擬合的測量觀念

官方 [Reference Fit](https://github.com/azakhary/humanoit/blob/main/docs/reference-fit.md) 說明多視角輪廓交集比（IoU）、投影邊界差，以及各部位控制。對照片輪廓可量化兩者偏差，再選擇修正參數。官方介面將模型投影間距與可觀測精度分開；遮蔽物、衣服、鏡頭差異及不可見深度會限制推論。源碼使用點約束與沿法線的距離殘差，並包含固定控制和對稱約束。重點是把 AI 的視覺判讀轉成有控制量、有殘差的幾何擬合過程。

## 本機 Agent 怎麼接上

瀏覽器編輯器載入資料包並保存私人工作資料。本機 Companion 提供經授權的限定服務，例如角色包、布料及其他選用模型；官方說明其監聽埠為 127.0.0.1:5868。MCP 是另外的本機配對服務，預設 5867，AI 客戶端用 stdio 連接，頁面則經已配對的 loopback WebSocket 接收。編輯、檔案、畫面擷取需不同權限；頁面負責驗證工具參數並執行與 UI 相同的編輯與復原。

可以學習原作者的 Agent 驗收設計（不需把一般文件系統開給網站）：

| 階段 | 官方 MCP 工具示例 |
|---|---|
| 確認目前專案／權限 | humanoit_inspect |
| 設計與應用部位 | humanoit_design_hair、humanoit_apply_hair_design、humanoit_read_pattern、humanoit_set_pattern |
| 檢核衣物 | humanoit_inspect_sewing、humanoit_bake_garment、humanoit_garment_bake_status |
| 產生證據 | humanoit_garment_fit_map、humanoit_capture_garment_detail、humanoit_check_garment_motion（需同意畫面擷取） |
| 保存成果 | humanoit_save_project，以已確認工作檔名保存並查詢成功狀態 |

完整 tool schema 應以實際配對後的工具清單為準，不把名稱當成可任意呼叫的 API。程式先預覽改動，保留可回退版本；單一寫入者儲存並驗證，逾時不盲目重做。

## 部署與授權

- 本機建議 Node.js 22.12+、桌面 Chrome/Edge。讀取官方安裝指引，於取得程式後執行 npm ci、npm run setup:local、npm run dev。官方 README 表示初次瀏覽器會抓約 83 MB 角色資料；某些選用資產／工具需要額外檔案和平台依賴。Companion 的 NeDO 及照片髮型模型有另外的安裝流程。
- **程式 MIT 不代表全部角色素材 MIT。** 官方 LICENSES.md 將原創程式與三張 Soft Porcelain v1 貼圖列在 MIT；Epic 人物模型、rig、材質及 OpenRigLogic 需按各自條款，Momentum 資料與 AnyHair 各有 Apache-2.0 授權，NeDO Blender integration 有 GPL-3.0-or-later 等授權，SAFE-Hair 相關模型列為內部非商業研究用途。每個輸出前查來源資產及可再散布性。
- 本次研究僅讀原始碼、文件並測了不需任何角色資料的 morph 函式；尚未安裝 Companion 或下載需要同意條款的資料包，未宣稱實際人體模型可發布。

## 驗收與可重用提示詞

| 項目 | 測試方法 |
|---|---|
| 身形、臉部 | 正、側、背與斜視角同尺度；固定控制點及已知身高；保留量測 CSV、輪廓 IoU、可比較的誤差。 |
| 衣物 | 測縫線、身體穿插、材質貼圖、活動姿態；靜態與動態分開驗收。 |
| 頭髮、表情和骨架 | 確認髮際與眼球位置、眨眼與笑容、關節彎曲；引擎匯入後重試。 |
| 交付 | 保留原專案、版本、材質與合法來源清單，GLB/OBJ 在目標工具實際開啟；編輯器的外觀不必然完整匯出。 |

> 研究或製作人物時，採既有合法參數人體與可量測的多視角參考。先鎖定尺度、相機和原始資料，依序擬合整體身形、臉部標記、髮束、服裝與骨架。每一階段保存候選，輸出量測、輪廓及多視角對照。若透過 MCP 操作，先確認工作專案與權限，使用官方工具 schema 執行小批量變更；有需要的地方請求畫面或本機檔案權限，驗證後才存檔。匯出後在 Blender 或目標引擎實際核對光影與動作。檔案授權與個人照片的使用範圍必須一致。

## 心得

真正值得借鏡的是「模型本身有可控制參數，AI 操作這些參數並取得客觀回饋」。可以將同樣的設計概念用於建物 BIM 或參數化街景：先建立結構及資產資料，再讓 AI 依參考圖修改特定部件，紀錄幾何差異，保存候選並逐項驗收。如此才有機會把生成式 AI 的視覺理解轉成可修改、可回退、可精確檢核的三維工作流程。

官方文件：[Local setup](https://github.com/azakhary/humanoit/blob/main/docs/local-setup.md) · [Companion](https://github.com/azakhary/humanoit/blob/main/docs/companion.md) · [MCP architecture](https://github.com/azakhary/humanoit/blob/main/docs/browser-and-mcp.md) · [Licenses](https://github.com/azakhary/humanoit/blob/main/LICENSES.md) · [Game engine material guide](https://github.com/azakhary/humanoit/blob/main/docs/game-engines.md)


## 圖像參考

![Humanoit 官方編輯器畫面，Avetis Zakharyan；原始文件圖，本次未安裝軟體。](assets/rule48-official-preview.jpg)

Humanoit 官方編輯器畫面，Avetis Zakharyan；原始文件圖，本次未安裝軟體。 [來源](https://github.com/azakhary/humanoit/blob/main/docs/images/editor.webp)

![原始 morph.js 函式的合成頂點實測；只驗證加權位移。](assets/rule48-morph-test.svg)

原始 morph.js 函式的合成頂點實測；只驗證加權位移。 [來源](https://github.com/azakhary/humanoit)

## 流程圖

![依官方文件整理的參數化人物建模及本機 Agent 工作流。](assets/study-48-workflow-illustrated.png)

依官方文件整理的參數化人物建模及本機 Agent 工作流。
