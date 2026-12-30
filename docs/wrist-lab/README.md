# 手腕 X 光影像處理｜研究實驗與 DEMO

## 課程目的

只使用傳統影像處理及基礎演算法，自動分割頭狀骨、舟狀骨、月狀骨，再分別估計兩組關節間隙（C–S、C–L）。GT 只在開發觀察與評估使用，預測程式不讀 GT。

## 執行 DEMO

1. 安裝 Python 3.10–3.12，執行：
   ```bash
   python -m pip install -r requirements.txt
   python run_prediction.py --images Public_20/images --output Student_Output
   ```
2. `run_prediction.py` 為 H8 + J3（平均寬度誤差最低）。
3. 若要測位置較平衡的 H8 + J2，執行 `python run_prediction_J2.py --images Public_20/images --output Student_Output_J2`。
4. 可指定單張 650×650 的 BMP／PNG／JPG 或原圖資料夾；實際路徑換成本機位置。老師 GUI 讀取輸出資料夾即可，只有算分時需要 GT。
5. 老師提供的新影像才是獨立檢核。不能在測試時讀真值或依檔名硬編碼答案。

## 兩種精簡 DEMO

- H8：亮度正規化、允許骨形重疊、沿輪廓法線取候選位置、以動態規劃選連續輪廓；月狀骨先依影像亮暗反差平移定位。
- J3：用 H8 的頭狀骨輪廓估計兩處關節搜尋帶，沿暗縫以動態規劃找連續路徑，再用 60%（C–S）、75%（C–L）亮度恢復找兩側關節面。
- J2：同樣使用兩處不同的亮度門檻，但保留原 E5 的頭狀骨定位流程。
- JSW：沿曲線弧長每 0.5 px 取樣，再算雙向平均最近點距離。
- 輸出三張 .npy 遮罩、jsw_results.json、joint_contours.json、jsw_overlay.png。

兩個精簡程式各自逐張核對 20 張，輪廓與 JSW 數值完全等同研究版；不依檔名改變預測。

## 方法實測

| 方法 | 頭狀骨 Dice | 舟狀骨 Dice | 月狀骨 Dice | 平均 Dice |
|---|---:|---:|---:|---:|
| G2 原版 | .859 | .798 | .718 | .792 |
| H1 連續搜尋 | .888 | .847 | .759 | .831 |
| H8 連續搜尋＋月狀骨平移 | .888 | .847 | .793 | .843 |

| 方法 | C–S MAE | C–L MAE | 兩處平均 | 關節面位置偏差 |
|---|---:|---:|---:|---:|
| E5 原版 | 1.53 px | 2.07 px | 1.80 px | 6.19 px |
| J2 兩縫不同亮度門檻 | 1.53 px | 1.58 px | 1.56 px | 6.04 px |
| J3 連續定位與不同亮度門檻 | 1.57 px | 1.46 px | 1.51 px | 6.49 px |

J3 寬度誤差最低，J2 是本次主要候選中位置與寬度都較平衡者。老師同時檢查輪廓位置與寬度。

## 實驗重現

```bash
python benchmark.py --data Public_20 --out results
```

34 種固定方法各預測 20 張，共 680 次預測。每張選用哪個方法與檔名無關；先完成所有預測，再讀 GT 評估。

列舉 4,845 個「4 張保留測試、16 張選法」組合，依其餘 16 張選 Dice 最高及 MAE 最低的候選，選完才取 4 張成績。外層平均 Dice .888/.847/.767，MAE 1.59/1.56 px。這些重疊組合不是 4,845 張獨立影像；候選開發曾看過部分課程例圖及彙總分數，是回溯性驗證。

## 檔案

- run_prediction.py：H8 + J3，最小寬度誤差版本。
- run_prediction_J2.py：H8 + J2，輪廓位置較平衡版本。
- wrist_methods.py：34 種候選原始碼。
- benchmark.py：使用課程影像重算完整指標及分組。
- all_4845_folds.csv：全部組合與各組測試結果。
- Student_Output：H8 + J3 的 20 張預測檔，供私人課程檢核；不包含教師 GT。
- 匯入線上面板的私人實驗資料檔保存原圖與疊圖、各方法評估數據；請勿公開轉傳。

## 參考

- Manos et al. (1994). 傳統灰階腕骨區域分割。 https://doi.org/10.1016/0169-2607(94)90074-4
- Jantan et al. (2019). DP-GICOV 連續腕骨輪廓搜尋。 https://doi.org/10.18517/ijaseit.9.1.4455
- Huo et al. (2017). Automatic Quantification of Radiographic Wrist Joint Space Width of Patients With Rheumatoid Arthritis. https://doi.org/10.1109/TBME.2017.2659223
