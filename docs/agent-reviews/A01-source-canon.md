# A01 首輪審查：原始來源與正典分層

- 日期：2026-11-28
- 檢查基準：development/agent-review-system，流程建立後 HEAD 4cc80e2857dd927639e0db9a1e66e5bae3ef6dfc
- 結論：FAIL（來源追蹤不足；不代表原始內容遺失）

## 檢查範圍
README、docs/MIGRATION_GAPS.md、docs/ORIGINAL_GPT_RECOVERED_SPEC.md、engine/MASTER_GAMEPLAY_CONTRACT.md、database/world.json、original/docs/霍格華茲資料庫完整度稽核.md、original/global/hogwarts/canon-school-timeline.md、original/global/magic/spells/README.md、original/global/magic/potions/README.md。

## 已確認
1. 原始 GPT 指令以原文保存；新版契約聲明遇到衝突時應依原始文件明示優先級處理。
2. world.json 有 source_registry，但多數只指向整個資料夾，無逐條來源映射。
3. 原著學年時間線文件明確自稱索引，並要求事件日期、傷亡、參與者與細節回查小說。
4. 咒語與魔藥 README 明確指出初始索引不完整、配方缺漏不得補造成正典。
5. 資料庫稽核文件已明確區分百科覆蓋率與模擬可用度，並提供正典來源分層原則。

## 缺陷
### A01-01｜P1｜時間線事件缺少逐事件來源
- 證據：original/global/hogwarts/canon-school-timeline.md 只有事件摘要；未逐項記錄小說卷冊／章節或官方來源。
- 影響：主持者可能把摘要誤當精確日期或完整事件，造成錯誤劇情鎖定。
- 驗證：抽查任一學年事件，確認無法從該事件直接追溯原始章節。
- 修正：新增事件級 source_ids、媒介層級、核對狀態與日期精度欄位；不確定保持 partial/unverified。

### A01-02｜P1｜資料庫來源登錄粒度過粗
- 證據：database/world.json source_registry 的來源多為 original/global/... 目錄，而非每筆資料或條目 ID。
- 影響：新增 NPC、咒語、地點時無法可靠判斷來源與版本。
- 修正：建立 sources.json，為條目建立 source_id、source_type、locator（書名章節／官方頁面）、claim_supported、confidence、checked_at。

### A01-03｜P2｜譯名規則沒有可機器檢查的詞彙表
- 證據：engine 契約要求皇家出版社譯名，但未見完整譯名 mapping 與一致性測試。
- 影響：同一人物／地點可能出現不同譯名。
- 修正：先建立高頻角色、地點、咒語的別名表，逐步擴充，不自行創造未確認譯名。

## 未確認
- GPT Builder 未匯出的 Knowledge 附件是否存在；repo 文件已說明無法從舊 repo 證實。
- 事件摘要中每個具體細節尚未逐章回查。

## 建議下一步
先做 source registry 與 timeline event provenance，不應先擴寫無來源百科條目。

## 修正追蹤（2026-11-28）
- 已新增 database/source_registry.json，將原始主持指令、NPC、物件、課程、地點、咒語及魔藥索引登錄為來源 ID。
- 咒語／魔藥／地點／課程／roster 已連結 source_ids，CI 會驗證來源檔案與 ID。
- **仍 FAIL：** source_locator 尚未逐項連至原著書名章節或官方頁面；原始專案索引不能代替原著章節證據。


### 條目來源行定位補強（2026-11-28）
- 新增可重現來源索引，將 62 條咒語與 21 條魔藥全部匹配至 repo 保存的原始專案文件行（83/83）。
- 索引輸出明確標記 locator 為 `project_source_line`，不會把專案整理文件冒充小說章節或官方原始資料。
- **仍 FAIL：** 時間線事件及各項正典主張尚未逐條回查原著卷冊／章節；來源行定位只是改善專案內可追溯性。


## 人物來源分層補強（2026-11-28）
- source_registry 新增 7 筆官方 Wizarding World 人物補充來源，source_type=official_supplement，並以 URL 欄位與 repo 內部檔案路徑分開。
- 新增 `database/npc_fact_records.json`，22 筆人物事實逐條綁定 source_ids、time_scope、source_status 與 narrative_use。
- 對全系列回顧資料加上時間範圍限制；例如 Harry／Ron／Hermione 的友誼標為在 1991-1992 學年逐步形成，而不是開學前已達最終關係。
- 官方補充來源只作人物資料補強，未被偽裝成原著章節；A01-01 的事件級小說章節定位及 A01-02 的完整正典 claim traceability 仍 FAIL。
