# AI 寫程式後，人還需要看程式碼嗎？

[原影片](https://youtu.be/8Y6ovXMrdVs) · [8 月訪談](https://youtu.be/zcLPGC-tvgk) · [9 月訪談文字](https://www.aviator.co/podcast/uncle-bob-martin-ai-clean-code)

## 背景
Robert C. Martin（Uncle Bob）是《Clean Code》作者。2026 年 8 月與 9 月的兩場訪談中，他分享自己如何從逐行審查程式碼，改為由 Agent 實作、人類審查系統架構與成果。

## 摘要
AI 的產出速度已超過人類逐行審查的速度，因此他將注意力移到模組、依賴關係和自動測試。核心是用可驗證的工程標準約束程式，而不是降低品質要求。

![變異測試如何抓錯](assets/study-code-test.png)

AI 生成示意。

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
- 我更重視 Agent 能否提出可重現的驗收證據，而非它寫了多少程式碼。
- 可以先用一個 Agent 完成小任務，必要時才增加獨立驗收角色。
- 自動測試負責可量化品質；涉及架構、安全和需求取捨，仍需人類判斷。

這是 Uncle Bob 的個人實驗，不能直接推論所有專案都適合不讀程式碼。Simon Willison 主張正式產品仍須理解並審閱程式；Linux 核心的貢獻規則也要求人類審查 AI 產出的程式碼並負責。

[Simon Willison](https://simonwillison.net/2025/Mar/19/vibe-coding/) · [Linux 核心規範](https://kernel.org/doc/html/latest/process/coding-assistants.html)
