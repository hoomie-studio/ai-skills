# Generative Fill：補出攝影測量沒拍到的地方

#研究

[原始示範](https://www.instagram.com/reel/Dgkb3izBPHk/) · [FacaDiffy 論文](https://doi.org/10.5194/isprs-annals-X-G-2025-261-2025)

![生成補窗不能代替現場測量](assets/study-26-dialogue-v4.png)

![遮蔽立面、未知區域與生成補全](assets/study-26-technical-v4.png)

用街景照片重建建築立面時，樹木或停在路旁的車可能擋住窗戶。沒有任何照片看見那扇窗，三維模型就可能留下缺口。Generative Fill（生成式填補）利用周圍已知窗戶的形狀與排列，推測缺失的區域。原始示範沒有公開具體演算法。

Shih 等人（2020）以含顏色和距離資訊的 RGB-D 影像補全遮蔽處，讓人從新角度觀看。Fröch 等人（2025）的 FacaDiffy 則用雷射掃描及只有外部形體的 LoD2 建築模型辨認未觀測區域，再用微調的 Stable Diffusion 推測門窗等細節，協助更精細的 LoD3 建模。

## 原論文如何判斷哪些窗戶沒拍到？

FacaDiffy 原圖的綠色表示模型表面與雷射掃描相符，紅色表示有衝突，黑色是沒有觀測到的區域。模型利用這些資訊辨認哪裡缺資料，再推測可能的門窗。右側生成的結果需另用實拍資料核對。

![FacaDiffy 利用光線與建築模型建立缺失區域圖，並補全被遮擋的立面](https://github.com/user-attachments/assets/f1f02d4f-c9ba-4387-a09b-833e048c2114)

Fröch 等人（2025），FacaDiffy 圖 1（CC BY 4.0）。黑色代表未觀測區域，綠色與紅色代表觀測與模型相符或有衝突。

| 方法 | 補全對象 | 用途 |
| --- | --- | --- |
| 3D Photo Inpainting（2020） | 顏色、深度 | 新視角呈現 |
| FacaDiffy（2025） | 立面未知區域、開口 | LoD3 語意建模；作者報告偵測率提升 22% |

論文報告使用衝突區域圖時，LoD3 開口偵測率提升 22%。這個指標描述偵測成果，與窗戶的位置或尺寸是否準確是不同問題。

## 研究構想

如果模型用途是街景展示，補齊外觀有價值；如果要測量窗戶尺寸或檢查裂縫，就必須保留哪些部分是真實觀測、哪些是 AI 推測。可以用完整立面當基準，遮住其中一扇窗後再讓 AI 補出來，比對位置與大小。 實驗可比較傳統補洞、一般生成式填補及具幾何約束的方法，記錄窗戶範圍重疊程度（IoU）、尺寸差異、點雲距離與跨視角一致性。

## 延伸閱讀

- [3D Photo Inpainting 專案](https://shihmengli.github.io/3D-Photo-Inpainting/)
- [FacaDiffy 研究程式](https://github.com/ThomasFroech/InpaintingofUnseenFacadeObjects)
- [玻璃立面分割與修復（2023）](https://doi.org/10.1016/j.jag.2023.103242)
