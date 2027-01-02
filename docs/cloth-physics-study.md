# 布料物理：張力、撕裂、濕潤與人體貼合

[Blender Wizardry｜WET Nylon v7.1](https://www.instagram.com/reel/DhikQtDuPm_/)

![原影片四個時間點](assets/study-34-cloth-physics.jpg)

Blender Wizardry 的 WET Nylon v7.1 展示了布料與液體的互動。液體沿著織物表面流動，布料留下不規則裂口，裂口周圍還能看到拉長的纖維。作者提到這次改進了張力和撕裂系統，並加入粉色亮粉液體，但沒有公開完整節點或演算法。

## 物理原理

| 概念 | 作用 |
|---|---|
| 張力 (Tension) | 抵抗拉伸 |
| 壓縮、剪切、彎曲 | 皺褶及布面變形 |
| Collision / Self Collision | 避免穿模與自相交 |
| Tearing | 過度拉伸時分離網格邊 |
| 黏性、重力 | 液體流動速度與方向 |
| Wetmap | 接觸位置的濕潤程度 |

Blender 的 [Cloth Dynamics](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/simulation/cloth_dynamics.html) 提供布料碰撞及撕裂；[Dynamic Paint](https://docs.blender.org/manual/en/dev/physics/dynamic_paint/canvas.html) 可輸出濕潤程度貼圖，搭配材質調整反射和色澤。若要模擬真正的液體，則可研究[流體的黏性與擴散](https://docs.blender.org/manual/en/latest/physics/fluid/type/domain/liquid/diffusion.html)。這些是可行的相關工具，但未確認原作者的實作。

## 學習心得

衣服會動不代表物理正確。先確保人物骨架與網格合理，接著測試衣物在不同姿態下的拉伸、皺褶和碰撞，再加入濕潤或其他複雜材質。網頁若要即時模擬，還要另外測試瀏覽器端的效能及碰撞行為。

## 進階案例：MetaCloth 如何讓衣服貼合人體？

[影片｜3dbimops1](https://www.instagram.com/reel/DhmxYaUAcSD/) · [Zack Z 的技術說明](https://x.com/MENGYIZHANG10/status/2137807935019598166)

影片在 Unreal Engine 5.8 展示貼身衣物：人物彎腰時，兩側仍貼合人體，中央布面則依重力自然下垂。這個案例同時呈現模擬網格及渲染結果，並量測衣服與身體的間距。

| 影片量測 | 結果 |
|---|---|
| 布料網格、離線模擬頻率 | 10,640 頂點、120 Hz |
| 兩側（60 個點）間距中位數 | 2.36 mm |
| 中央（15 個點）間距中位數 | 16.17 mm |
| 兩側取樣在 3 mm 內 | 93.1% |

兩側要貼合，中央卻要保留垂墜空間。不能要求所有衣服頂點都貼在皮膚上。120 Hz 是離線物理運算頻率，不代表即時播放幀率。

### 背後的技術：NeDO 與軟組織碰撞

作者的相關說明提到神經變形最佳化器（Neural Deformable Optimizer，NeDO）及降階有限元素法（Finite Element Method，FEM）。前者逐步計算布料網格的位置，後者讓人體軟組織能受衣物壓力產生形變。雙向接觸可讓衣服與人體互相施力。

![原論文圖2：衣服穿模比較](assets/study-34-nedo-comparison.png)

由左至右：ContourCraft、SENC、NeDO。來源：Zhou et al. (2026)，[Neural Deformable Optimizer](https://arxiv.org/html/2612.31513v2)，圖 2（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。

NeDO 每次只更新一小步頂點位置，並在迭代中限制會造成碰撞穿透的位移。原論文在特定服裝動畫測試中達到零相交；這與 MetaCloth 的 93.1% 貼合比例是不同指標。

### 日後建模時如何應用？

1. 先完成角色人體比例、骨架及獨立服裝網格，分開模擬網格與精細渲染網格。
2. 在 Blender 或 Unreal 設定重力、伸縮、彎曲、人體碰撞與布料自碰撞；固定部位和自由垂墜部位使用不同權重。
3. 用同一段彎腰、抬手、轉身動畫測試。檢核穿模、布面異常拉伸、固定區與垂墜區的間距，各種衣服分區訂定合適標準。
4. 基礎模擬完成後，再用 NeDO 開源預訓練模型與相同動作比較效果、計算耗時；網頁版可另評估 WebGPU 移植。

[NeDO 開源程式、模型及範例](https://github.com/zhojyu/nedo)（官方測試環境 Linux／NVIDIA CUDA 12） · [NeDO-Web-Sim](https://github.com/scottstts/NeDO-Web-Sim) · [Unreal Chaos Cloth](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview) · [Blender 碰撞設定](https://docs.blender.org/manual/en/5.3/physics/cloth/settings/collisions.html)。MetaCloth 完整專案與實作參數尚未確認公開，以上為可驗證的延伸技術。


## 流程圖

![人體與骨架、服裝網格、物性與碰撞、逐幀模擬及結果檢查。生成流程示意。](assets/study-34-workflow-illustrated.png)

人體與骨架、服裝網格、物性與碰撞、逐幀模擬及結果檢查。生成流程示意。
