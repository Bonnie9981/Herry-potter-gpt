# 開發內部進度板

> 本文件是主持者的工作追蹤，不是遊戲內世界狀態。Repo 目前為 public，因此此路徑不具私密性；不可放入私人資訊、金鑰或個資。

最後更新：2026-11-28
基準分支：main
工作分支：development/agent-review-system
基準 commit：279a6ffba26b93b81c053828bc532ef4aca6a5e1

## 總狀態
- 階段：Phase 1 — 核心資料結構與回歸測試修復
- 開局狀態：BLOCKED（暫不開始遊戲）
- Agent 審查：A01–A08 首輪已執行；A01/A02/A03/A04/A05/A07 FAIL，A06/A08 PASS WITH NOTES
- 獨立 Critic：BLOCKED，待第一輪修正及 CI 實跑後獨立複查
- 自動化：新增存檔遷移、世界資料完整性及原始物件互動測試步驟；等待 Actions 實跑結果
- 完成率：不以主觀百分比計算；依驗收項目證據更新

## Agent 工作佇列
| ID | 狀態 | 首輪工作 |
|---|---|---|
| A01 原始來源／正典 | FAIL | 原始指令逐條對照新版契約；盤點 canon/inference/unverified/conflict |
| A02 世界資料庫 | FAIL | 地點、時間、課表、年表、制度與地理資料完整度 |
| A03 NPC 社會模擬 | FAIL | NPC roster、資料欄位、知識來源、行程與離屏測試 |
| A04 規則／狀態 | FAIL | 時間、移動、能力、關係、任務與事件狀態轉移 |
| A05 魔法／魔藥 | FAIL | 咒語與魔藥條目來源、效果、限制及製程完整度 |
| A06 物件／環境 | PASS WITH NOTES | 原版物件情境移植、狀態一致性與互動覆蓋率 |
| A07 存檔／完整性 | FAIL | schema、版本遷移、SIM 隔離、未知欄位保留 |
| A08 敘事／玩家體驗 | PASS WITH NOTES | 玩家自主權、第二人稱、繁中、節奏與禁則 |
| A09 獨立 Critic | BLOCKED | A01–A08 有可檢查報告及修正候選後執行 |

## 已知風險（待本輪 Agents 重新驗證）
1. database/npcs.json 目前 NPC 記錄為空，與引擎完整 NPC 契約不匹配。
2. database/locations.json 地點資料量少，缺少支援路徑、距離、存取限制的完整結構。
3. database/world.json 的 classes/items/events 等索引存在空集合，校曆與時鐘資料未完整建立。
4. 咒語、生物、植物、魔藥等原始百科本身也有缺漏；保存原檔不等於百科完整。
5. 原版物件情境與舊測試尚未全面接入新版 CI。
6. saves/current-game.json 與 saves/SIM-TEMPLATE.json 版本不同，需要明確遷移策略。
7. 目前 CI 主要驗 JSON、必要檔案、天賦欄位、存檔隔離及 reference；不足以證明主持模擬品質。

## 已完成的第一輪修正（待 CI 驗證）
- NPC template 新增 knowledge_item、memory_entry、schedule_entry、來源規則及結構化事件／行動欄位；未捏造 NPC roster。
- 八個已恢復地點保留原始名稱，補上空間圖欄位；未知路線、樓層、耗時仍為 null/unknown，沒有虛構城堡地圖。
- 新增 clock_model 與移動政策，明確不將模擬時鐘冒充正典時間資料。
- 新增 source_registry.json，登錄已確認存在的專案來源檔案；逐事件／逐條正典章節定位仍待補。
- 新增 migrate_save.py，提供明確 1.0.0→2.0.0 遷移；未知欄位保留在 legacy_fields，原始檔不覆寫。
- 新增存檔遷移、世界資料完整性測試；CI 接入原始物件互動回歸測試。
- 新增敘事 QA 清單。

## 仍未解決的主要缺口
1. NPC roster 仍為空；需先依模擬年份選核心正典角色並逐筆查證來源，不能憑空生成全校名單。
2. 地點目前只有八個名稱；連接關係、樓層、門禁與耗時仍未知，資料結構補齊不等於地圖完成。
3. 時鐘與課表尚未建立可供正式模擬使用的已核實資料；課表只能在選定學年後按來源建立或明確標 simulation_rule。
4. 咒語／魔藥逐條百科仍不完整；效果評估框架已存在，但不代表條目資料完整。
5. 物件狀態機與正式存檔 adapter 尚未整合；原始 deterministic scenarios 已納入 CI，仍需 Actions 實跑。
6. A04 的時間／狀態轉移、A05 的百科逐條來源與 A09 獨立紅隊尚未通過。

## 開局門檻
- [ ] A01–A08 首輪審查均有證據報告
- [ ] 所有 P0 缺陷已修正並回歸通過
- [ ] NPC 知識邊界、時間空間、物件狀態、存檔隔離有自動化測試
- [ ] 原版物件情境測試已接入並執行
- [ ] A09 獨立 Critic 結論至少 PASS WITH NOTES，且無未解 P0
- [ ] 主持者完成一次完整模擬 dry-run，包含存檔恢復
- [ ] 所有未完成 P1 均有明確風險接受理由

## 工作日誌
### 2026-11-28
- 確認 repo main 基準 commit。
- 建立 development/agent-review-system 分支。
- 建立 A01–A09 多 Agent 分工制度。
- A01–A08 首輪審查報告已完成，位於 docs/agent-reviews/。
- 已提交第一輪核心修正及測試；尚未取得 GitHub Actions 執行結果，不將測試標記為通過。
