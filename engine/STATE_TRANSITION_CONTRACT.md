# 狀態轉移與事件紀錄契約

版本：1.0.0

此文件定義主持層每次改變世界狀態時，最低限度需要留下的紀錄。它與 `scripts/state_integrity.py` 的驗證器配套；**不是完整的霍格華茲即時遊戲引擎**，不會自行決定玩家行動結果或產生正典課表。

## 1. Action entry

每個有持續狀態影響的行動，應以 `database/entity_templates.json` 的 `action_entry` 為基礎，記錄：

- action_id、actor_id、action_type
- started_at、ended_at、duration_minutes
- location_before、location_after
- costs、preconditions、outcome
- event_id、cost_reason、duration_source_status

規則：
1. duration_minutes 必須是非負整數；不得以 true/false 代替數字。
2. 若同時提供起訖時間與耗時，三者必須一致。
3. 已結算的行動必須連結 event_id。
4. 估算耗時標記 simulation_rule 或 inference；不可假稱原著明示。

## 2. NPC 知識與記憶

- 每筆已知事實必須能追溯至來源、事件或提供資訊的人。
- 推論必須記錄 inference_basis；信心程度不能代替來源。
- 秘密需標記 is_secret 及 disclosure_conditions。
- 記憶需連結 event_id，或標記其來源種類。
- 同一 NPC 的已知日程不得在同一 day_pattern 內重疊；未知 day_pattern 不得擅自當作同一天。

## 3. 物件與庫存

- item_id 在同一個庫存快照內唯一。
- quantity 必須是有限、非負數值，不能是布林值或 NaN。
- 物件若以 holder_id 表示由角色持有，就不能同時以 location_id 表示獨立放置在世界中；若有需要記錄持有人所在位置，應放在角色狀態，不重複佔用物件位置欄位。
- 消耗、轉移、借用、歸還與修理需在事件紀錄留下前後狀態。

## 4. 事件紀錄

- 每個 event_id 唯一且不可缺漏。
- 事件記錄需支援時間、地點、參與者、目擊者、直接後果、延遲後果與知情狀態。
- NPC 記憶與知識更新應引用事件 ID，不能將同一事件自動同步給所有角色。

## 5. 位置與移動

- 只有明確存在的 connection 才能當作已確認路線。
- 未知 travel time 保持 null；不得補出精確分鐘數。
- 若未來新增路線，connection 的 target_id 必須指向已存在 location_id。
- 移動行動需記錄起點、終點、耗時與使用的路線／例外。

## 6. 目前自動驗證範圍

`scripts/state_integrity.py` 與 `scripts/validate_data.py` 目前會檢查：
- NPC 知識來源、推論依據、秘密揭露條件、記憶來源及行程衝突
- 庫存 item_id 唯一、數量有效及持有人／位置互斥
- event_id 唯一
- action duration 與時間戳一致
- 世界地點、來源 ID、年代 roster、課程教師與咒語／魔藥目錄引用

尚未自動化：完整 NPC 決策模擬、跨場景路徑規劃、課表自動排程、關係因果推論、魔法結果模擬。這些仍需後續工程與主持 dry-run 驗證。

## 7. 時鐘實作

- scripts/world_clock.py 提供確定性 advance_clock 與 build_action_record。
- 預設不替使用者猜測時區；世界設定若指定 Europe/London，呼叫時應傳入 IANA timezone 名稱。
- 指定 IANA 時區時，耗時以 UTC 經過時間計算，再轉回當地時區，以正確處理夏令時間切換。
- 時區、日期及學年屬模擬設定；不可將主持者設定冒充小說明示的完整校曆。
