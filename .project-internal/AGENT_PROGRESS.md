# 開發內部進度板

> 本文件是主持者的工作追蹤，不是遊戲內世界狀態。Repo 目前為 public，因此此路徑不具私密性；不可放入私人資訊、金鑰或個資。

最後更新：2026-11-28
基準分支：main
工作分支：development/agent-review-system
基準 commit：279a6ffba26b93b81c053828bc532ef4aca6a5e1

## 總狀態
- 階段：Phase 0 — 建立獨立審查流程
- 開局狀態：BLOCKED（暫不開始遊戲）
- Agent 審查：首輪已執行 4/8（A01、A02、A03、A07）；四份報告均 FAIL，已建立具體缺陷與修正方向
- 獨立 Critic：尚未執行
- 自動化：Workflow 已加入 PR；尚未取得 Actions 執行結果
- 完成率：不以主觀百分比計算；依驗收項目證據更新

## Agent 工作佇列
| ID | 狀態 | 首輪工作 |
|---|---|---|
| A01 原始來源／正典 | FAIL | 原始指令逐條對照新版契約；盤點 canon/inference/unverified/conflict |
| A02 世界資料庫 | FAIL | 地點、時間、課表、年表、制度與地理資料完整度 |
| A03 NPC 社會模擬 | FAIL | NPC roster、資料欄位、知識來源、行程與離屏測試 |
| A04 規則／狀態 | NOT RUN | 時間、移動、能力、關係、任務與事件狀態轉移 |
| A05 魔法／魔藥 | NOT RUN | 咒語與魔藥條目來源、效果、限制及製程完整度 |
| A06 物件／環境 | NOT RUN | 原版物件情境移植、狀態一致性與互動覆蓋率 |
| A07 存檔／完整性 | FAIL | schema、版本遷移、SIM 隔離、未知欄位保留 |
| A08 敘事／玩家體驗 | NOT RUN | 玩家自主權、第二人稱、繁中、節奏與禁則 |
| A09 獨立 Critic | BLOCKED | A01–A08 有可檢查報告及修正候選後執行 |

## 已知風險（待本輪 Agents 重新驗證）
1. database/npcs.json 目前 NPC 記錄為空，與引擎完整 NPC 契約不匹配。
2. database/locations.json 地點資料量少，缺少支援路徑、距離、存取限制的完整結構。
3. database/world.json 的 classes/items/events 等索引存在空集合，校曆與時鐘資料未完整建立。
4. 咒語、生物、植物、魔藥等原始百科本身也有缺漏；保存原檔不等於百科完整。
5. 原版物件情境與舊測試尚未全面接入新版 CI。
6. saves/current-game.json 與 saves/SIM-TEMPLATE.json 版本不同，需要明確遷移策略。
7. 目前 CI 主要驗 JSON、必要檔案、天賦欄位、存檔隔離及 reference；不足以證明主持模擬品質。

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
- A01、A02、A03、A07 已完成首輪證據審查，報告位於 docs/agent-reviews/；均因缺口判定 FAIL，尚未修正。
