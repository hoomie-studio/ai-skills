---
date: 2026-12-07
tags: [未來SKILL, 架構圖, QGIS, ArcGISPro, Python, Word, Prompt]
---

# 未來作業與專案通用 Skill 總架構圖

**[AI 通用規則網站（GitHub Pages）](https://hoomie-studio.github.io/ai-skills/)**

本資料夾（`notes/06_未來SKILL/`）整理了一套**不綁定特定研究區（不限臺灣）與不綁定特定分析工具**的標準化工作流。未來無論是哪個國家、哪種災害或跨領域分析任務，只要直接帶走這個資料夾，就能維持完全一致的製圖品質、程式圖表風格、Word 報告排版與明確任務規格。

## 整體工作流與 Skill 關聯圖

```mermaid
flowchart TD
    U["簡短抽象想法 / 新作業題目"] --> S5["05 跨領域提示詞規格化 Skill\n將抽象想法轉成 6 模組明確任務規格書"]
    S5 --> PLAN["明確可執行的任務規格\n(背景、限制、步驟、討論、交付、定義)"]

    PLAN --> S1["01 QGIS 泛用製圖與出圖 Skill\nPyQGIS 批次分析與 300 DPI 主題地圖"]
    PLAN --> S2["02 ArcGIS 泛用時空與 3D Skill\nMCP + ArcPy 混用：動態時間軸與 3D 場景"]
    PLAN --> S3["03 Python 程式分析與圖表 Skill\nMatplotlib / GeoPandas / GIF 統一地圖視覺語言"]

    S1 -->|"統一風格：Arial、白底 85% 圖例含單位\n極簡無多餘註解、300 DPI _en.png"| S4["04 Word 學術報告撰寫與排版 Skill\n綁定 Report_Template.docx"]
    S2 -->|"統一風格：Arial、Rocket 高對比色階\n鎖定 3D 視角、右上角白底 85% 圖例"| S4
    S3 -->|"統一風格：Arial、白底 85% 圖例含單位\n去框線雜訊、300 DPI _en.png / .gif"| S4

    S4 --> OUT["最終定稿報告 (.docx / .pdf)\n+ 動態附件 (.gif)"]
```

## 資料夾檔案清單

| 檔案 | 用途 | 適用情境 |
| :--- | :--- | :--- |
| [[01_QGIS泛用製圖與出圖Skill]] | QGIS 圖層管理、坐標投影、符號與 300 DPI 出圖標準 | 任何地區、任何空間分析與靜態主題地圖 |
| [[02_ArcGIS泛用時空與3D視覺化Skill]] | ArcGIS Pro 的 MCP＋ArcPy 混用、時間軸與 3D 場景出圖 | 任何時空動態播放、3D 視覺化與多解析度比較 |
| [[03_Python程式分析與圖表視覺化Skill]] | Python 程式分析、統計圖表與動態 GIF 的視覺規範 | 任何用程式產圖、畫統計圖或做動畫的分析任務 |
| [[04_Word學術報告撰寫與排版Skill]] | 學術 Word 報告架構、表格、圖說與去 AI 味寫作規則 | 所有中文／英文課程報告與專案文件 |
| [[05_跨領域提示詞規格化Skill]] | 將簡短口語轉為 6 模組明確規格書（跨領域通用） | GIS、軟體開發、商業企劃、設計、研究等任何領域 |
| `Report_Template.docx` | 純格式空白 Word 範本（Calibri、無個人資訊與舊作業殘留） | 產出新 Word 報告時直接當作底板讀取 |
