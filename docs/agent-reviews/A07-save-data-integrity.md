# A07 首輪審查：存檔與資料完整性

- 日期：2026-11-28
- 檢查基準：development/agent-review-system，流程建立後 HEAD 4cc80e2857dd927639e0db9a1e66e5bae3ef6dfc
- 結論：FAIL（新模板與舊存檔的遷移契約缺失）

## 檢查範圍
saves/SIM-TEMPLATE.json、saves/current-game.json、database/schema.json、database/entity_templates.json、scripts/validate_data.py、engine/MASTER_GAMEPLAY_CONTRACT.md 第 13 節。

## 已確認
1. SIM-TEMPLATE.json save_version 為 2.0.0，具 SIM-NNN、world_clock、world_state、npc_states、event_log、timeline、pending_changes 等欄位。
2. current-game.json save_version 為 1.0.0，save_id 為 main，欄位結構不同，沒有 simulation_id，並使用舊版 attributes、quest_flags。
3. validate_data.py 目前檢查空白模板的 placeholder save_id 與玩家姓名為 null，但沒有檢查 current-game 的版本遷移或完整 schema。
4. 新契約要求未知欄位保留，但目前未見可執行的 round-trip 或 migration 測試。
5. SIM-001 舊存檔與空白模板的隔離要求已存在，但測試只涵蓋部分靜態欄位。

## 缺陷
### A07-01｜P1｜1.0.0 → 2.0.0 沒有遷移規則
- 證據：current-game.json 與 SIM-TEMPLATE.json 欄位及版本不同；未見 migration script 或 migration map。
- 影響：舊存檔讀取時可能漏掉欄位、錯誤映射或把舊 main 當成新遊戲。
- 修正：新增明確 migration manifest；先將 current-game 標記為 legacy fixture 或明確遷移到 SIM ID，禁止靜默自動轉換。

### A07-02｜P1｜存檔驗證未涵蓋必要狀態與未知欄位保留
- 證據：scripts/validate_data.py 只 parse JSON 並驗部分必要欄位，未使用 JSON Schema 驗證 save_version、event references、NPC knowledge 或 pending changes。
- 影響：資料格式正確但語意損壞的存檔仍會通過 CI。
- 修正：建立 versioned schema；新增 unknown-field round-trip、event ID 唯一性、SIM 隔離、inventory non-negative 與 references 測試。

### A07-03｜P2｜現行 main 存檔名稱容易被誤認為正式遊戲
- 證據：saves/current-game.json save_id=main 且 player.name=null。
- 影響：新對話可能誤把它當成已啟動遊戲。
- 修正：若確認它只是舊版空白樣本，移入 legacy/ 或加上明確 fixture 標記；不要直接刪除。

## 建議下一步
先定義 migration map 與 save status semantics，再改動存檔格式。保留原始 current-game 作為可回溯來源。

## 修正追蹤（2026-11-28）
- 新增 migrate_save.py，僅支援明確 1.0.0→2.0.0，要求指定 SIM ID，原始檔不覆寫，未知 top-level/player/world_clock 欄位保留。
- 以 repository current-game fixture 與 synthetic unknown fields 執行遷移測試；5 項遷移測試通過。
- 新增庫存、事件、行動及來源引用驗證；新版 CI 23 tests PASS。
- **狀態調整：PASS WITH NOTES。** 舊檔仍不會自動遷移；使用者必須明確指定新 SIM ID 並檢視輸出。
