# 桌面 AI 角色：從影片生成到即時互動

來源：[零度解說原影片（2026-09-16）](https://www.youtube.com/watch?v=JUu_J2NvoDA)｜[作者圖文教學與工作流](https://www.freedidi.com/25480.html)

![作者的合成參考圖：左側固定桌面，右側提供人物外型](assets/study-40-desktop-reference.png)

上圖是原作者提供的合成參考圖。左側決定空間、沙發和視角，右側決定人物外型；輸出只呈現左側的空間與其中的人物。[原圖](https://www.freedidi.com/wp-content/uploads/2026/09/H3%E5%8F%82%E8%80%83%E5%9B%BE_%E7%94%B5%E8%84%91%E6%A1%8C%E9%9D%A2_%E6%B2%99%E5%8F%91_%E4%BA%BA%E7%89%A9.png)

## 1. 桌面角色的原理

看似有人坐在電腦桌面上，還能起身、走出畫面、換裝再回來。作者的做法是先準備沙發背景與透明人物圖，在 ComfyUI 中使用 MiniMax H3 生成有聲影片，模擬固定桌面上的互動情境。影片中的對白及動作是事先安排的；真正隨使用者說話而回應的程式，需要另外實作。

MiniMax H3 能同時讀取文字、影像等參考資料，並生成影片與聲音。官方釋出的本地模型基礎解析度以約 768 像素短邊為主，常用訓練片段約 5–15 秒。原作者建議 30 秒；超過訓練長度的原生節點雖可設定，但品質與記憶體負擔需要實測，第一版宜從短片段開始。

## 2. ComfyUI 工作流

| 元件 | 用途 |
| --- | --- |
| 參考圖 | 決定場景及角色外型 |
| 擴散模型（Diffusion Model） | 生成連續的畫面和聲音 |
| 文字編碼器（Text Encoder） | 將提示詞轉為模型可理解的表示 |
| 影音自編碼器（VAE） | 解碼模型生成的影像與音訊 |
| 微調權重（LoRA） | 可選的加速或風格調整 |

使用官方「MiniMax H3 R2V（Reference to Video，參考圖生成影片）」工作流，將兩張參考圖分別接入。先用低解析度、短片段確認構圖與角色一致，再提高解析度。原作者採用左右合成圖；獨立接兩張參考圖是依照目前官方工作流整理的替代方案，不能聲稱已重現原影片。

## 3. 如何維持一致性

把提示詞拆成固定規則與可變動作。固定角色的五官、髮型、身材、鏡頭位置、沙發位置與光源色溫；每次只替換動作、服裝或台詞。

換裝安排在角色完全離開畫面時，避免直接要求模型在鏡頭內改變衣服。若要做真正的桌面應用，系統圖示、時間、字幕及操作按鈕由程式另外顯示，不讓生成模型重繪文字。

## 4. 進一步做到即時互動

先將人物的待機、聆聽、思考、說話等動作做成片段，使用者開口才啟動語音辨識；語言模型生成回覆後，交給語音合成播放，畫面依目前狀態切換動作。單靠預生成影片不能匹配任意文句的嘴型；若要求真正同步，需另外接入即時口型驅動或可控制的角色模型。

心得：這個方法有意思的地方，是先用影片解決人物外型與動作質感，再把互動控制交給程式。第一版就能檢查人物是否自然、背景是否穩定，之後才增加真正的語音功能，不必一開始就建立完整三維人物。

## 可交給其他 AI 的實作規格

這份規格是依原作者教學及官方工具文件提出的可重複實作路線，尚未實際生成樣片或驗證本地設備。執行者需回報實測結果，不能將此規格當作已完成的軟體。

### A. 環境與取得方式

1. 確認作業系統、GPU 及可用記憶體／磁碟，不擅自下載大型模型或購買付費服務。
2. 安裝支援 H3 的最新版 [ComfyUI](https://www.comfy.org/)，從 Template Library / Video 選 MiniMax H3 R2V；基本模板需要 0.30.0 以上，依官方最新文件確認版本。
3. [官方 R2V JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_r2v.json)；[官方續接模板](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_i2v_continuation.json)。保留實際下載版本與工具版本。
4. 優先用模板的缺檔提示取得匹配檔案；來源 [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3)。R2V 使用 ref2va 權重，不能拿 fl2va 替換同一節點。

| ComfyUI/models/ 子目錄 | 官方 R2V 預設所需檔名 |
|---|---|
| diffusion_models | minimax_h3_ref2va_pruned_int8_convrot.safetensors |
| text_encoders | qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors |
| vae | minimax_h3_video_vae_int8_convrot.safetensors |
| vae | minimax_h3_audio_vae_fp32.safetensors |
| loras | minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors（模板使用的選用加速權重） |

官方文件所列預設主模型檔約 21 GB；較小 pruned_w6a8 約 16 GB，需 ComfyUI 0.38.0 以上，另有編碼器與影音解碼器。檔案大小不等於執行所需顯示記憶體。硬體不符時先停下回報，而非保證能跑或擅自改用付費服務。H3 權重有使用授權條款，商業輸出須查官方授權。

### B. 輸入素材與參數

- scene.png：16:9 固定鏡頭背景。第一版選擇光源清楚、空間簡單、單一沙發的場景；不需要畫入假桌面文字。
- character.png：原創成年角色或取得使用許可的人物正面參考圖。清楚臉部與衣著，背景簡單。
- 同一組素材不要改位置、比例、曝光或色溫。可另存 scene-with-ui.png（模擬桌面展示用途），實際應用不讓模型重畫系統 UI。
- 把 scene.png 接到 Reference to Video 的 ref_image_0，character.png 接到 ref_image_1；提示詞以 <Picture 1>、<Picture 2> 分別指定用途。確認兩個參考節點的條件確實接到採樣器。
- 預覽：模板的約 0.4 MP（16:9 選項標示 864×480）、24 fps、5 秒設定（124 幀，實際約 5.17 秒）。固定 seed 42；關閉 Turbo，採樣步數 20；採樣器 res_multistep，排程 simple。其餘保持模板預設，記錄實際值。相同素材先試 20 與 25 步，只改一項。
- 定稿：使用官方約 1 MP（長寬 1344×768，略非精確 16:9，可在成品裁切／補邊至目標比例）、24 fps。短片先驗收後續接；不把 30 秒當成必然可穩定生成的長度。

### C. 可替換提示詞（固定場景與角色）

```text
<Picture 1> defines the actual room: the sofa, wall, surface textures,
lighting, framing, and camera. <Picture 2> defines the identity and
appearance of the same adult character. Only one scene appears in the
final video. Keep both references consistent.

Fixed locked-off camera, natural material texture and exposure.
Do not alter the room, sofa, camera angle or character identity.
Leave the left area free for subtitles rendered by the application.
Use restrained, physically plausible movement; no sudden appearance,
duplicate body parts, face change, flickering fabric or extra lettering.

[0–2s] The character sits on the sofa at the right and quietly looks
toward the camera, breathing and blinking naturally.
[2–5s] She gently nods once and returns to the starting resting pose.
No speech, no background music. Optional quiet ambient room tone only.
```

此提示詞是依官方 R2V 語法獨立寫的第一輪測試，不是原作者整段提示詞。其他動作同樣保持固定段落，只替換末尾時間軸。如果示例模型音訊仍有背景聲，後製移除，不將它疊到正式語音。

### D. 產出可接續的動畫素材

| 檔案 | 行為 | 轉換條件 |
|---|---|---|
| idle.mp4 | 坐姿、眨眼、呼吸 | 未接收對話時循環 |
| listening.mp4 | 安靜聆聽、輕微點頭 | 麥克風開始到辨識結束 |
| thinking.mp4 | 微小視線及姿勢變化 | 等待模型回覆 |
| speaking.mp4 | 可重複的上半身動作 | 語音播放期間；非精確口型 |
| leave.mp4 / return.mp4 | 走出／走入同一方向 | 明確事件觸發 |

使用前段尾幀作下段起始參考。可以使用官方 I2V 續接模板做短連續鏡頭，或使用 R2V 保持相同參考。片段長度 5–10 秒，長段先分割；重複走位、切點及背景不一致需修正。用 FFmpeg 取首尾幀、檢查播放、整理成一致的編碼（MP4 / H.264 / yuv420p / 24 fps，16:9）。用實際首尾幀對照，不能單靠種子判斷影片一致。

### E. 互動程式（延伸）

第一版先用 HTML / CSS / JavaScript 實作按鈕或文字輸入，再接語音。背景影片與文字／控制列分層，避免把介面烘進影片。若要成為桌面視窗，再使用 [Tauri](https://v2.tauri.app/reference/javascript/api/namespacewebviewwindow/) 封裝；視窗可選透明與置頂，並須保留關閉和暫停控制。

狀態流程：

- idle：播放待機，等待使用者點擊麥克風或輸入框。
- listening：擷取授權後的音訊，顯示辨識文字；送出後停止錄音。
- thinking：將辨識文字交給語言模型，等待回覆。
- speaking：播放語音合成結果，字幕直接由回覆文字呈現；音量波形使用實際音訊。如果只是 speaking.mp4，不宣稱嘴型對應文字。
- 完成或取消：停止語音、回到 idle。發生離線或辨識錯誤時保留文字輸入。
- 任意真人音色複製或真實人物外貌需取得本人許可；記憶資料提供可查看、刪除的功能。不要把錄音或金鑰放進公開前端。

語音可從 [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API) 試起；瀏覽器支援及是否本機處理因環境而異，須實測和告知使用者。

### F. 驗收及交接

1. 同時看首幀、中段、尾幀：臉與髮型、沙發位置、光影方向是否穩定？
2. 逐次播放 5 秒短片，檢查手部、腿部、布料、頭髮及自然入／出畫面；衣服變換不得在鏡頭內融化。
3. 對照 idle 的第一幀與最後一幀、各片段接點，沒有明顯跳動才保留。
4. 測試錄音授權、停止／取消、語音回覆及恢復待機；輸入兩個以前沒寫好的問題，確認回覆確實不同。字幕必須來自真實辨識或語言模型回覆。
5. 交接 assets/（兩張參考圖與各影片）、workflow.json、prompts.md、settings.json（模型版本、種子、實際參數）、README（安裝、執行與測試）、results.md（逐項驗收和仍未完成事項）。不要只傳渲染圖；影片、工作流與操作入口需可開啟。

來源：
- 原作者：[圖文教學](https://www.freedidi.com/25480.html)／[影片](https://www.youtube.com/watch?v=JUu_J2NvoDA)
- [MiniMax H3 官方架構與開源說明](https://www.minimax.io/news/minimax-h3-open-source)
- [ComfyUI H3 官方總覽](https://docs.comfy.org/tutorials/video/minimax/minimax-h3)／[原生 R2V 與續接工作流](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native)
- [官方模型檔](https://huggingface.co/Comfy-Org/MiniMax-H3)
- [Tauri WebviewWindow](https://v2.tauri.app/reference/javascript/api/namespacewebviewwindow/)／[MDN Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API)


## 流程圖

![固定外型與場景、生成短片、續接片段、即時互動及桌面部署。流程示意，非原工具截圖。](assets/study-40-workflow-illustrated.png)

固定外型與場景、生成短片、續接片段、即時互動及桌面部署。流程示意，非原工具截圖。
