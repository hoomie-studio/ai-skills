---
date: 2026-12-07
tags: [未來SKILL, Python, 資料視覺化, Matplotlib, 圖表規範]
---

# 03｜Python 程式分析與圖表視覺化 Skill

當未來任務改用 **Python 程式（Matplotlib、Seaborn、GeoPandas、Pandas、PIL）** 完成資料分析、統計圖表、靜態地圖或動態 GIF 時，所有產出的圖片必須**延續 QGIS 的核心視覺概念與字體規格**，讓整份報告不論圖來自 QGIS、ArcGIS 還是 Python，風格都完全一致。

## 1. 字體與字級規範（對齊 QGIS 標準）
在腳本開頭統一鎖定字體與負號顯示：
```python
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Arial"]
plt.rcParams["axes.unicode_minus"] = False
```
- **主標題（`suptitle` / `title`）**：**Arial 16–18 pt Bold**（`#1B2631`）
- **子圖標題（`(a)`、`(b)`、`(c)`）**：**Arial 12–13 pt Bold**，靠左對齊（`loc="left"`）
- **座標軸名稱（`xlabel` / `ylabel`）**：**Arial 11–12 pt**，**必須包含單位**（例如 `Count (events/day)`、`Distance (km)`、`Longitude (°E)`）
- **刻度文字（`tick_params`）**：**Arial 10 pt**
- **圖例（`legend`）**：標題 **11–13 pt Bold**、內容 **10–11.5 pt**

## 2. 圖例與配色規範（對齊 QGIS 與 ArcGIS）
- **白底 85% 透明圖例**：
  ```python
  leg = ax.legend(
      title="Variable (unit)",
      frameon=True,
      facecolor="white",
      framealpha=0.85,
      edgecolor="#788088",
  )
  leg.get_title().set_fontweight("bold")
  ```
- **配色一致**：
  - 單變數強度／風險：使用具亮暗漸進的色階（如暖紅橘階或 Rocket 色階），避免彩虹色（jet/rainbow）。
  - 多組對比（如短／中／長視窗或不同分類）：使用低飽和、高區辨度的協調色（如磚紅 `#C0392B`、暖橘 `#E67E22`、穩重藍 `#2980B9`、深灰 `#2C3E50`）。
  - 強調重點時用高對比主色，其餘背景項目用淺灰（`#BDC3C7`）退後。

## 3. 極簡圖面與去雜訊原則
- **只放必要資訊**：保留主標題、子圖標、座標軸（含單位）與圖例；**不放多餘副標題、底部資料來源或長篇文字框**（解讀寫在報告正文）。
- **乾淨格線**：只開次要方向淡虛線格線（`ax.grid(axis="y", linestyle=":", alpha=0.5)`），不讓格線喧賓奪主。
- **避免缺字與亂碼**：符號一律使用純 ASCII（`>=`、`<=`），避免在部分字型中變成方塊 `□`。

## 4. 動態 GIF 與程式製圖規範
- **動態 GIF（如時間軸播放）**：採「左空間分布＋右時間進度條」雙欄設計，讓讀者一眼看懂當下時間點在整體序列的位置；幀率約 500–700 ms/frame，輸出檔名加上 `_en.gif`。
- **靜態匯出規格**：一律白底（`facecolor="white"`）、**300 DPI** PNG、`bbox_inches="tight"`、檔名加上 `_en.png`。
- **程式分析防呆**：涉及空間距離／面積一樣先用 `GeoDataFrame.to_crs(epsg=...)` 轉當地公尺制投影再算，不在經緯度下直接計算。
