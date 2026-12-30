# 手腕 X-ray 傳統影像處理｜研究實驗與 DEMO

## 執行 DEMO

1. 安裝 Python 3.10–3.12。
2. 在本資料夾執行：
   ```bash
   python -m pip install -r requirements.txt
   python run_prediction.py --images Public_20/images --output Student_Output
   ```
   `--images` 可以指定任意 650×650 BMP／PNG／JPG 或裝有影像的資料夾。路徑須換成你本機實際位置。
3. 教師的 GUI 讀取 `Student_Output`，可展示三個骨頭的 .npy 二值遮罩及每張的關節輪廓和 JSW。只有評估時需要 GT。
4. 新測試影像不必提供 GT 便可預測；老師提供標註後才可以算 Dice、AE。

## 精簡程式（run_prediction.py）
- G2：灰階亮度正規化 → 通用重疊骨形 → ±28 px 法線搜尋暗縫 → 平滑曲線 → 三個獨立遮罩。
- E5：通用頭狀骨 × 窄搜尋帶 → 兩個關節搜尋帶 → 動態規劃找連續暗縫 → 各自找局部亮度恢復 60% 的兩側輪廓。
- JSW：四條輪廓以 0.5 px 弧長重取樣 → C–S、C–L 分別算雙向平均最近點歐氏距離。
- 輸出：3 張 .npy 遮罩、jsw_results.json、joint_contours.json、jsw_overlay.png。
精簡程式與研究版 G2/E5 已逐張比較（20/20），輪廓與 JSW 數值一致；與輸入檔名無關，不需要任何 GT。

## 所有實驗
```bash
python benchmark.py --data Public_20 --out results
```
此指令只將教師 GT 用在預測完成後，計算 Dice、AE/MAE、對應關節面的距離。23 個固定候選各預測 20 張，共 460 次預測。每個方法在一張影像上只需預測一次，因為它不訓練模型，也不使用同組其他影像。
再列舉 4,845 個「4 張測試、16 張選法」組合，分別以剩餘 16 張的最大平均 Dice、最小平均 MAE 選候選，選完才取外層 4 張的成績。輸出完整 CSV。
這些組合彼此重疊，不等於 4,845 個獨立影像資料集。開發過程曾觀察部分公開 GT 與公開資料的整體分數，因此此分析為探索性穩定性評估，不稱為完整盲測。現場 DEMO 的未見影像才是外部驗收。

## 方法結果（實測）
G2：頭狀骨 Dice .859、舟狀骨 .798、月狀骨 .718，平均 .792。
E5：C–S MAE 1.53 px、C–L MAE 2.07 px，平均 1.80 px；另計四條 GT 關節面位置偏差平均 6.19 px。
完整 C(20,4) 的外層平均 Dice .859/.794/.714；MAE 1.55/2.09 px。最差組合的月狀骨 Dice 為 .427，仍需改善。

## 檔案
- run_prediction.py：只保留 G2/E5 的執行入口。
- wrist_methods.py：保留所有候選方法。
- benchmark.py：以 20 張課程影像重算指標和全部組合。
- all_4845_folds.csv：各組成員、用 16 張選出的兩個方法、4 張測試結果。
- Student_Output：20 張公開課程影像的預測成果（不含原始 GT）。私人檔案，不公開發布。
- 線上面板的私人匯入檔提供原圖、各方法預測及 GT 疊圖，供課程本人比較；請勿公開轉傳。

參考：Huo et al. (2017), *Automatic Quantification of Radiographic Wrist Joint Space Width of Patients With Rheumatoid Arthritis*. IEEE Transactions on Biomedical Engineering. https://doi.org/10.1109/TBME.2017.2659223
