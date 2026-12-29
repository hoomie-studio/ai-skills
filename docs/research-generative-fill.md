# Generative Fill：補出攝影測量沒拍到的地方

#研究

[原始示範](https://www.instagram.com/reel/Dgkb3izBPHk/) · [FacaDiffy 論文](https://doi.org/10.5194/isprs-annals-X-G-2025-261-2025)

![FacaDiffy 利用光線與建築模型建立缺失區域圖，並補全被遮擋的立面](https://github.com/user-attachments/assets/f1f02d4f-c9ba-4387-a09b-833e048c2114)

Fröch 等人（2025），FacaDiffy 圖 1（CC BY 4.0）。黑色代表未觀測區域，綠色與紅色代表觀測與模型相符或有衝突。

街景照片常被車輛、樹木和行人擋住。以建築立面為例，重建後在原本被遮蔽的窗戶或牆面會留下缺口。當視角移動，這些缺口就會變得明顯；生成式填補（Generative Fill）可依周圍影像推測缺失的顏色或深度。原始示範未揭露具體演算法。

Shih 等人（2020）利用單張 RGB-D 影像，將顏色與深度建成分層表示，再補全遮蔽區域。Fröch 等人（2025）則使用雷射掃描點雲及 LoD2 建築模型，透過光線分析找出立面的已知、衝突與未知區域，再以微調的 Stable Diffusion 補全未知部分。兩者都在補資訊，但第二種方法直接針對建築幾何及開口。

## 兩種方法

| 方法 | 補全對象 | 用途 |
| --- | --- | --- |
| 3D Photo Inpainting（2020） | 顏色、深度 | 新視角呈現 |
| FacaDiffy（2025） | 立面未知區域、開口 | LoD3 語意建模；作者報告偵測率提升 22% |

## 研究構想

這個方向適合研究建築立面重建的缺漏問題。比較傳統補洞、一般生成式填補和具幾何約束的生成式方法：先用完整立面資料建立基準，再模擬不同遮蔽比例，對照保留的實測影像或點雲。評估開口 IoU、尺寸差異、點雲距離及跨視角一致性。

我尤其想把生成內容與實測資料分開。看起來像窗戶的生成結果並不證明現地有窗戶；若成果用於工程檢測，未知區仍應標示為推測，不能把生成裂縫、構件或尺寸當成實測。

## 延伸閱讀

- [3D Photo Inpainting 專案](https://shihmengli.github.io/3D-Photo-Inpainting/)
- [FacaDiffy 研究程式](https://github.com/ThomasFroech/InpaintingofUnseenFacadeObjects)
- [玻璃立面分割與修復（2023）](https://doi.org/10.1016/j.jag.2023.103242)
