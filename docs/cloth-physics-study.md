# 布料物理：張力、撕裂與濕潤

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
