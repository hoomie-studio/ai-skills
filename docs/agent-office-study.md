# 3D Agent 辦公室如何呈現工作進度？

[原始 Threads 參考](https://www.threads.com/share/J3pvnt6jx)

同時開著好幾個 Agent 時，要知道誰在做什麼，往往得把每個聊天視窗都打開。虛擬辦公室把這些工作放進同一個空間，各個 Agent 有自己的座位。

我喜歡參考案例裡可以走近工位的設計。看到某個角色在打字，就走過去看看它的任務和回覆；左邊有人等審核，也能一眼發現。

![都在打字，事情有進展嗎？／看工位就知道任務進度。](assets/study-agent-office.png?v=cc4eac76)

## 開源案例
| 案例 | 授權 | 可參考的功能 |
| --- | --- | --- |
| [Agent Office 3D](https://github.com/vitormenoli/agent-office-3d) | MIT | 支援第一人稱巡視、角色視角、即時狀態及瀏覽器 Demo；實況由 Claude Code 事件提供。 |
| [The Roving Office](https://github.com/atlassian-labs/roving-office) | Apache 2.0（程式碼） | 等角視角與角色動作；以不同 Agent 的事件更新工作室。商標素材另有授權限制。 |

[Agent Office 3D Demo](https://vitormenoli.github.io/agent-office-3d/) · [Roving Office Demo](https://therovingoffice.com/office/TEST-0000)

## 工作台有哪些必要功能？
| 元素 | 做法 |
| --- | --- |
| 空間 | 簡單辦公室、MIRA 管理桌與各 Agent 工位。 |
| 角色 | 同一套原創 2.5D／3D 風格。工作時打字、眨眼，等待時停下；不以動畫冒充工作。 |
| 互動 | 點角色或走近工位，查看姓名、角色、任務、狀態與成果。對話框顯示簡短的指令與回報。 |
| 狀態 | 待命、工作中、等待審核、已完成、失敗。無資料顯示未知，不假造進度。 |

## 我的學習心得
我會先把辦公室做得像一個真的能用的工作台。比如 Codex 正在修改網頁，點開工位就能看見它的任務。如果它卡住了，角色停止打字，並顯示需要處理的問題。這比純粹讓角色動起來更有用。

互動版可先用 Three.js 做場景；即時工作狀態則需要連接實際事件資料，公開頁面不顯示私人指令。
