# 非 RTK 空拍機如何製作正射圖？

#研究

[原始 Threads](https://www.threads.com/@vinoisme/post/DhiCwVKmekq) · [道路 GCP 文獻](https://doi.org/10.3390/rs12152447)

![校正控制點與獨立檢核點的區別](assets/study-25-dialogue-v4.png)

![地面控制點與獨立檢核點的差別](assets/study-25-technical-v4.png)

一般空拍機的照片也有 GPS，為什麼拼出來的道路仍可能和工程圖對不上？@vinoisme 使用 DJI Mini 5 Pro 拍攝 64 張道路照片，結合 GPS、地面控制點及地形資訊，輸出 TWD97 GeoTIFF。正射影像是把拍攝角度與地形造成的變形校正後，能用於平面地圖套疊的影像；貼文沒有公開獨立檢核誤差。

GPS 先告訴軟體相機大概在哪裡，影像匹配找出重疊照片中的相同道路特徵。控制點是地面上已測量真實座標的位置，用來修正整張圖的位置及變形。檢核點則不參與校正，只檢查校正完成後的座標誤差。

## 道路兩側的控制點為什麼要交錯配置？

原圖在同一路段測試不同數量的控制點。紅點是事先測過真實座標的地面位置，分布在道路兩側；這些位置協助校正長條影像。點若集中於同一側，另一側及遠端可能仍有偏移。

![道路兩側交錯布設 7、9 與 11 個控制點的試驗配置](https://mdpi-res.com/remotesensing/remotesensing-12-02447/article_deploy/html/images/remotesensing-12-02447-g008-550.jpg)

2020 年道路攝影測量研究，圖 8（CC BY 4.0）。紅點為不同組合的 GCP 配置。

原研究以不同控制點配置比較誤差。平面 RMSE 代表水平座標誤差，高程 RMSE 代表垂直座標誤差；兩者以所有獨立檢核點的誤差計算。

| 文獻 | 方法／結果 |
| --- | --- |
| 2020，道路控制點配置 | 2.1 km；9–11 點交錯於兩側，平面 RMSE 2.8–2.9 cm、高程 5.5–5.7 cm。 |
| 2025，Mini 3 與 RTK 比較 | Mini 3 + GCP：11.02 cm；Matrice 350 RTK：4.09 cm，為該研究的定位 RMS。 |
| 2025，深度學習正射圖 | 學習式特徵、SLAM 姿態估計與即時拼接。 |

## 研究構想

如果使用 AI 影像匹配（SuperPoint + LightGlue），能否讓非 RTK 空拍機在較少控制點下達到同樣精度？使用相同照片、固定獨立檢核點，對照傳統 SIFT 與 AI 匹配，改變控制點數量和分布，量測平面／高程 RMSE、道路邊緣偏差、匹配成功率、外業與處理時間。

## 延伸閱讀

- [Mini 3／RTK 比較](https://ojs.sites.ufsc.br/index.php/fig/article/view/8830)
- [深度學習即時正射圖](https://ieeexplore.ieee.org/abstract/document/11126873)
- [LightGlue](https://github.com/cvg/LightGlue)
- [OpenDroneMap GCP](https://docs.opendronemap.org/gcp/)
- [Cloud Control](https://isprs-annals.copernicus.org/articles/X-1-2024/191/2024/)
