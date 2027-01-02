# 3DGS 動態光照與沉浸式線上展演

[Esteban Stjepanek 原始作品](https://www.instagram.com/reel/DhhQjbSyjST/) · [PlayCanvas 日夜切換範例](https://developer.playcanvas.com/tutorials/gaussian-splat-physics-and-relighting/)

![同一庭院白天與夜間小型展演的概念比較](assets/study-30-3dgs-day-night.png)

Esteban Stjepanek 在 Houdini 中利用 Gaussian Splats 改造已重建的巷弄。影片約 19 秒，鏡頭穿過狹窄街道，兩側牆面不斷彎曲，原本寫實的空間變得像夢境。這是 3DGS 的空間形變展示，尚未證明它使用了即時重新打光或多人漫遊。

## 3DGS 為什麼不能直接切換白天黑夜？

一般 3DGS 從多角度照片學會場景在拍攝時的樣子，陽光與陰影已混入高斯點的顏色。把整個畫面調暗會留下原本的日照陰影。若希望夜間開燈後，周圍牆面重新變亮、物體投下新的陰影，就需要重新打光（Relighting）。

| 方法 | 用途 | 限制 |
| --- | --- | --- |
| 曝光、色調調整 | 快速改變氣氛 | 不會重新計算陰影 |
| 代理網格打光 | 即時太陽、燈光、陰影 | 依賴網格與場景吻合程度 |
| 可重新打光 3DGS | 分離材質與光照，重算陰影 | 需額外訓練與驗證 |

[PlayCanvas 官方範例](https://developer.playcanvas.com/tutorials/gaussian-splat-physics-and-relighting/) 掃描奧地利 Mödling 的庭院，按 N 可切換夜間模式。[實作文件](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/relighting/) 說明它先在簡化的場景網格上計算燈光，再把光照結果投到 3DGS；這是較容易做網頁 Demo 的方法。研究 [Relightable 3D Gaussians](https://nju-3dv.github.io/projects/Relightable3DGaussian/)（ECCV 2024）與 [GS-IR](https://arxiv.org/abs/2311.16473)（CVPR 2024）則進一步估計表面方向、材質和環境光照，讓光線變化更接近物理現象。

## 從 3DGS 場景到線上演唱會

想像一處白天可自由走訪的老建築庭院，入夜後燈光開啟，同一空間成為小型音樂會。訪客可用第一人稱行走、靠近舞台或站在不同位置聽表演。

| 功能 | 可採用的技術 |
| --- | --- |
| 場景重建 | 多視角影像、3DGS、簡化碰撞網格 |
| 日夜與舞台燈 | PlayCanvas 代理網格打光、方向光／點光源 |
| 自由探索 | 第一人稱相機、碰撞與行走範圍 |
| 空間音樂 | [定位音訊](https://developer.playcanvas.com/user-manual/audio/positional-audio/)、舞台音源 |
| 多人同時參與 | [Colyseus 狀態同步](https://docs.colyseus.io/state)、共同活動時間軸 |

## 學習心得

我會先做單人版的小庭院，讓使用者自由走動並切換白天與夜間，檢查光源位置、陰影方向、原始陰影殘留與手機幀率。確認光照效果後，再加入原創或已授權的音樂、多人房間與同步演出。靜態網站能展示場景及單人互動；多人即時活動仍需要伺服器。

## 流程圖

![多視角影像、原始3DGS、代理網格打光、投影回3DGS及互動驗收。生成流程示意。](assets/study-30-workflow-illustrated.png)

多視角影像、原始3DGS、代理網格打光、投影回3DGS及互動驗收。生成流程示意。
