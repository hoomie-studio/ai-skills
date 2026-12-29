# 非 RTK 空拍機如何製作正射圖？

#研究

[原始 Threads](https://www.threads.com/@vinoisme/post/DhiCwVKmekq) · [道路 GCP 文獻](https://doi.org/10.3390/rs12152447)

![道路兩側交錯布設 7、9 與 11 個控制點的試驗配置](https://mdpi-res.com/remotesensing/remotesensing-12-02447/article_deploy/html/images/remotesensing-12-02447-g008-550.jpg)

2020 年道路攝影測量研究，圖 8（CC BY 4.0）。紅點為不同組合的 GCP 配置。

工程人員希望用消費級空拍機拍出可與工程圖套疊的正射影像。@vinoisme 用 DJI Mini 5 Pro 拍攝 64 張道路照片，將照片 GPS、地面控制點、地形高差與街廓對位整合到工具中，輸出 TWD97 GeoTIFF。貼文呈現道路拼接成果，但未提供獨立檢核誤差。

普通 GPS 提供相機的初始位置，影像匹配則找出不同照片的共同特徵。束線平差連同實測控制點修正相機位置和三維幾何，再依地表模型消除地形和透視位移。道路很長、寬度窄，控制點若集中在一邊，容易產生局部變形。

## 相關研究

| 文獻 | 方法／結果 |
| --- | --- |
| 2020，道路控制點配置 | 2.1 km；9–11 點交錯於兩側，平面 RMSE 2.8–2.9 cm、高程 5.5–5.7 cm。 |
| 2025，Mini 3 與 RTK 比較 | Mini 3 + GCP：11.02 cm；Matrice 350 RTK：4.09 cm，為該研究的定位 RMS。 |
| 2025，深度學習正射圖 | 學習式特徵、SLAM 姿態估計與即時拼接。 |

## 研究構想

我想研究的是：在非 RTK 無人機的條件下，引入 AI 影像匹配是否能提升道路影像的幾何一致性，並減少外業控制點需求？AI 可以找出更多可靠的同名點，但同名點不是已知地面座標，不能直接代替獨立測量。

實驗可使用相同原始照片與固定檢核點，比較 SIFT 與 SuperPoint + LightGlue，再調整控制點數量、分布；記錄平面／高程 RMSE、道路邊緣偏差、匹配成功率、處理時間和外業成本。先找出傳統方法失效的情境，才知道 AI 要解決什麼。

## 延伸閱讀

- [Mini 3／RTK 比較](https://ojs.sites.ufsc.br/index.php/fig/article/view/8830)
- [深度學習即時正射圖](https://ieeexplore.ieee.org/abstract/document/11126873)
- [LightGlue](https://github.com/cvg/LightGlue)
- [OpenDroneMap GCP](https://docs.opendronemap.org/gcp/)
- [Cloud Control](https://isprs-annals.copernicus.org/articles/X-1-2024/191/2024/)
