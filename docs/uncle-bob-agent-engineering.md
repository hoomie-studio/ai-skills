# AI 寫程式後，人還需要看程式碼嗎？

[原影片](https://youtu.be/8Y6ovXMrdVs) · [8 月訪談](https://youtu.be/zcLPGC-tvgk) · [9 月訪談文字](https://www.aviator.co/podcast/uncle-bob-martin-ai-clean-code)

《Clean Code》的作者 Robert C. Martin（Uncle Bob）在 2026 年 8 月、9 月的訪談中談到一個很有意思的變化：他開始讓 Agent 寫程式，自己把更多時間花在系統架構與測試上。

假設程式規定 60 分及格，AI 卻寫成大於 60 分才及格。人不一定能在上百行程式中發現這個錯，但只要拿 60 分來測試，問題就會立刻出現。這就是他重視自動測試的原因之一。

![程式寫得再快，測試跟上了嗎？／拿 60 分測一次，就知道了。](assets/study-code-test.png?v=d389dcf8)

## 如何確保程式品質？
| 方法 | 用途 | 簡單例子 |
| --- | --- | --- |
| 單元測試（Unit Test） | 確認單一功能有沒有做對。 | 分數 60 分應判定及格。 |
| CRAP 指標 | 評估複雜度與測試覆蓋率所造成的修改風險。 | 複雜度 10：未測試為 110 分，覆蓋 50% 降至 22.5 分。 |
| 變異測試（Mutation Test） | 故意改錯程式，確認測試能否抓到錯誤。 | 把 ≥60 改成 >60，測試應判定失敗。 |
| 驗收測試（Gherkin／QA） | 用人類定義的情境確認整個功能運作符合需求。 | 輸入 60 分，介面顯示及格；刷新後結果仍正確。 |
| 架構審查（UML） | 檢視模組分工、依賴及資料流。 | 從架構圖確認成績計算與畫面顯示分離。 |

[CRAP 指標原始公式](https://testing.googleblog.com/2011/02/this-code-is-crap.html)

## 從多 Agent 到單 Agent
| 時間 | 做法 | 原因 |
| --- | --- | --- |
| 8 月 | 規格、實作、清理、變異測試、QA 五個角色分工。 | 品質較可控，但多次交接增加時間與重建上下文的成本。 |
| 9 月 | 與單一 Agent 討論、實作，保留自動驗證。 | 減少僵化流程，讓成熟的 Agent 承擔較完整任務。 |

## 我的學習心得
我以前容易把驗收做成「看畫面有沒有出來」。但一個按鈕能顯示，和它真的能執行功能，是兩回事。先把預期行為寫成測試，再讓 Agent 修改程式，才能知道改動有沒有破壞原本的功能。

正式產品的架構、安全與程式審查仍然重要。Simon Willison 及 Linux 核心的指引都強調這一點。

[Simon Willison](https://simonwillison.net/2025/Mar/19/vibe-coding/) · [Linux 核心規範](https://kernel.org/doc/html/latest/process/coding-assistants.html)
