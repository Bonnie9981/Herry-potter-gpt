# A04 首輪審查：規則與狀態工程

- 日期：2026-11-28
- 檢查範圍：engine/SIMULATION_RULES.md、engine/MASTER_GAMEPLAY_CONTRACT.md、database/simulation_modules.json、original/global/systems/state-model.md、original/global/systems/simulation-engine.md
- 結論：FAIL（規則描述完整，但缺少可機器驗證的世界狀態轉移核心）

## 已確認
1. 每回合流程涵蓋時間、位置、物件、NPC、任務、事件及連續性更新。
2. simulation_modules 將 world_calendar、class_schedule、economy、quests_events 分為模組，但多數只是欄位清單或待驗證狀態。
3. state-model 與 simulation-engine 是主持規則文件，未提供可直接執行的時間／位置／事件狀態機。
4. world.json 時鐘欄位仍為 null，沒有具體模擬啟動時的初始化規則。

## 缺陷
### A04-01｜P1｜缺少統一的行動成本／時鐘更新介面
證據：規則要求每個行動推進時間，但沒有統一的 action duration/event update contract。影響：同類行動在不同回合可能消耗不同時間，NPC 行程無法穩定同步。修正：每次狀態變更記錄 action_id、start/end、duration、location_before/after、cost_reason、event_id；未確定耗時標 simulation_estimate。
### A04-02｜P1｜世界狀態缺少一致性不變條件
證據：物件、NPC、任務與事件更新規則散在多文件，未有共用 invariants 清單。影響：位置、物件持有人、事件參與者與 NPC 記憶可能互相矛盾。修正：建立可自動測試的 invariants；狀態改變前後做 references 與單一持有者檢查。
### A04-03｜P2｜課表、日程與課程事件的衝突規則不夠具體
證據：課程模組只有欄位要求。影響：學生可能同時在不同課室上課。修正：排程衝突檢查；未取得正典課表時採模擬規則並明確標示。

## 建議
先實作不依賴特定劇情的時間推進與狀態差異記錄，再逐步接入課表、NPC 日程及事件觸發。
## 修正追蹤（2026-11-28）
- 新增 STATE_TRANSITION_CONTRACT、action_entry 及 scripts/state_integrity.py，檢查知識來源、秘密、行程、物件數量、事件 ID 與耗時一致性。
- 新增 23 項新版自動測試，含行程衝突、NPC 秘密來源、NaN／布林數量與時間戳一致性。
- **仍 FAIL：** 目前是資料不變條件檢查器，不是完整的時間推進、路徑規劃、NPC 決策或課表排程引擎。

### 後續補強（2026-11-28）
- 新增 scripts/world_clock.py 的 advance_clock/build_action_record，提供確定性耗時推進與行動紀錄。
- 支援指定 IANA timezone，透過 UTC 經過時間再轉回當地時間，避免夏令時間切換時把 60 分鐘算錯。
- 新增跨午夜、時區偏移、英國夏令時間切換及 action event link 測試。
- 最新 CI #92/#51：新版 29 tests PASS；原始物件 29 tests PASS。
- **仍 FAIL：** 尚無完整路徑規劃、課表排程、NPC 決策與事件觸發引擎；此工具只負責確定性時間計算。


### 最小整合路徑驗證（2026-11-28）
- 新增隔離式 dry-run：空白 save template → action clock → event log → NPC observed knowledge provenance → inventory ownership invariant → JSON serialize/restore。
- GitHub Actions #122 對應新版 33 tests PASS、原始物件互動 29 tests PASS，dry-run step PASS。
- **仍 FAIL：** 這只是 mechanics smoke test，沒有真正的 NPC 決策、城堡 pathfinding、課表排程或完整世界事件引擎；不能以此核准正式開局。
