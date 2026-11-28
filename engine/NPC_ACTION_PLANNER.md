# NPC 行動規劃器

`scripts/npc_action_planner.py` 從呼叫端已提供的候選行動中，挑選一個有明確目標、已解析時段與完整前置條件的行動。它只產生 plan，不執行行動、不修改 NPC 或世界狀態。

## 行動准入條件
- NPC 必須有已解析的 `scheduled` 日程，且世界時間位於該時段內；unknown 不代表有空。
- 候選行動必須綁定當前 schedule_id。
- 候選 goal 必須逐字存在於該 NPC 的 short_term_goals 或 long_term_goals。
- duration_minutes 必須是正整數。
- 所有前置條件都必須明確標記 satisfied；unknown／缺失均拒絕。
- 候選所需知識必須能通過 `knowledge_access`；不能使用 NPC 不知道的密語或情報。
- 若日程有 location_id，NPC current_state.location_id 必須明確相同；不規劃瞬間移動。

## 選擇與衝突
只在合格候選中依 priority 選擇最高者；最高優先級平手時回傳 conflict，不隨機挑選。未合格候選會回報原因。

## 不做的事
- 不創造 NPC 的私人目標、慾望、秘密或行動意圖。
- 不自行推進時間、不建立事件、不消耗物品、不改變關係。
- 不補造日程、位置或前置條件。
- 不會在沒有 active NPC state 的參考 roster 上執行。

目前 40 位 1991-1992 參考人物仍無完整目標、位置及個人日程，因此實際 roster 呼叫會保守地無法產生自主行動。此規劃器只提供可測的決策閘門，距離真正離屏自主模擬仍有狀態初始化、日程、地圖與行動執行器等缺口。
