# 3D Agent 辦公室如何呈現工作進度？

[原始 Threads 參考](https://www.threads.com/share/J3pvnt6jx)

## 背景
當多個 AI 同時工作，單靠聊天視窗很難快速知道誰正在執行、誰已完成、誰需要協助。虛擬辦公室將這些狀態放進可巡視的場景，讓每個 Agent 都有自己的工位。

## 摘要
參考貼文的重點是將角色、工位與工作訊息連在一起：可以走近員工、查看螢幕或任務，而不是只看一段循環動畫。

![Agent 辦公室互動概念圖](assets/study-agent-office.png)

AI 生成示意。

## 開源案例
| 案例 | 授權 | 可參考的功能 |
| --- | --- | --- |
| [Agent Office 3D](https://github.com/vitormenoli/agent-office-3d) | MIT | 支援第一人稱巡視、角色視角、即時狀態及瀏覽器 Demo；實況由 Claude Code 事件提供。 |
| [The Roving Office](https://github.com/atlassian-labs/roving-office) | Apache 2.0（程式碼） | 等角視角與角色動作；以不同 Agent 的事件更新工作室。商標素材另有授權限制。 |

[Agent Office 3D Demo](https://vitormenoli.github.io/agent-office-3d/) · [Roving Office Demo](https://therovingoffice.com/office/TEST-0000)

## 未來設計原則
| 元素 | 做法 |
| --- | --- |
| 空間 | 簡單辦公室、MIRA 管理桌與各 Agent 工位。 |
| 角色 | 同一套原創 2.5D／3D 風格。工作時打字、眨眼，等待時停下；不以動畫冒充工作。 |
| 互動 | 點角色或走近工位，查看姓名、角色、任務、狀態與成果。對話框顯示簡短的指令與回報。 |
| 狀態 | 待命、工作中、等待審核、已完成、失敗。無資料顯示未知，不假造進度。 |

## 我的學習心得
- 先做可操作的 Demo：用 Three.js 建立簡單場景，測試巡視、鏡頭與工位互動。
- 將狀態資料與角色動作分開。真實版再接 Agent 事件或經批准的 API，僅傳送必要欄位。
- 驗收時檢查角色和任務是否對得上、等待與錯誤是否清楚、手機與電腦是否順暢。

GitHub Pages 可呈現互動場景與模擬資料；若要即時顯示正在執行的工作，需要另外連接受控資料來源。私人指令與工作內容不得公開。
