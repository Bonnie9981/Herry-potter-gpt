# 開發內部進度板

> 本文件是主持者的工作追蹤，不是遊戲內世界狀態。Repo 目前為 public，因此此路徑不具私密性；不可放入私人資訊、金鑰或個資。

最後更新：2026-12-03
基準分支：main
工作分支：development/agent-review-system
基準 commit：279a6ffba26b93b81c053828bc532ef4aca6a5e1

## 總狀態
- 階段：Phase 1 — 核心資料結構與回歸測試修復；已建立 1991-09-01 開場場景主持資料包
- 開局狀態：BLOCKED（完整長期模擬尚未達開局門檻）
- 局部主持狀態：1991-09-01 PS7 八事件已有來源化主持資料包，可供場景範圍測試；不代表正式 SIM 已開局
- Agent 審查：A01–A08 首輪已執行；A01/A02/A04/A05 FAIL，A03/A06/A07/A08 PASS WITH NOTES
- 獨立 Critic：PASS WITH NOTES；A09 已完成獨立紅隊複查，仍有 4 項 P1 阻擋開局
- 自動化：最新 Agent Review Progress #822 PASS；42 JSON、216 新版測試、29 項原始物件回歸通過；SIM runtime 專項 12 tests PASS；有界 NPC 自主政策與開場場景主持資料包驗證通過
- 完成率：不以主觀百分比計算；依驗收項目證據更新

## Agent 工作佇列
| ID | 狀態 | 首輪工作 |
|---|---|---|
| A01 原始來源／正典 | FAIL | 原始指令逐條對照新版契約；盤點 canon/inference/unverified/conflict |
| A02 世界資料庫 | FAIL | 地點、時間、課表、年表、制度與地理資料完整度 |
| A03 NPC 社會模擬 | PASS WITH NOTES | NPC roster、資料欄位、知識來源、行程與離屏測試 |
| A04 規則／狀態 | FAIL | 時間、移動、能力、關係、任務與事件狀態轉移 |
| A05 魔法／魔藥 | FAIL | 咒語與魔藥條目來源、效果、限制及製程完整度 |
| A06 物件／環境 | PASS WITH NOTES | 原版物件情境移植、狀態一致性與互動覆蓋率 |
| A07 存檔／完整性 | PASS WITH NOTES | schema、版本遷移、SIM 隔離、未知欄位保留 |
| A08 敘事／玩家體驗 | PASS WITH NOTES | 玩家自主權、第二人稱、繁中、節奏與禁則 |
| A09 獨立 Critic | PASS WITH NOTES | A01–A08 有可檢查報告及修正候選後執行 |

## 目前仍需處理的風險
1. SIM runtime 現可將 40 位參考 NPC 初始化為 SIM-local active records，但其位置、活動、個人課表、私人目標、記憶及動態關係仍未知／空白；40 位只是非完整參考名冊。
2. 地點索引已擴充至 48 個節點，僅有 9 條 1991-09-01 入校場景日期限定路線；全年通行、樓層、門禁與移動耗時仍不完整，不能聲稱已完成可自由導航的城堡地圖。
3. 已有 1991-1992 科目目錄與 15 個第一學年事件節點、PS7 八事件開場時間線；逐週鐘點表、逐堂課日期及大部分日常事件仍未知。
4. 咒語 62 條、具名魔藥 21 條仍是部分索引；目前 6 條咒語與 2 條魔藥有原著章節定位，另有 8 條咒語交叉引用官方補充資料；完整魔藥配方不得推造。
5. CI 已驗證 42 JSON、204 新版測試與 29 項原始物件回歸；這些不代表完整 NPC 自主決策、全年時間推進或主持敘事已被自動證明。
6. 目前工作在 PR 分支，尚未合併 main；不會自行合併或改寫使用者的正式分支。
## 已完成的第一輪修正（GitHub Actions PASS）
- NPC template 新增 knowledge_item、memory_entry、schedule_entry、來源規則及結構化事件／行動欄位；另建 1991-1992 參考 roster（17 位教職員、23 位學生），不直接當作 active save。
- 地點索引擴充至 29 個名稱（8 個對話恢復名稱 + 21 個原始校園索引名稱），補上空間圖欄位；未知路線、樓層、耗時仍為 null/unknown，沒有虛構城堡地圖。
- 新增 clock_model 與移動政策，明確不將模擬時鐘冒充正典時間資料。
- 新增 source_registry.json，登錄來源檔案及狀態；逐事件／逐條正典章節定位仍待補。
- 新增 migrate_save.py，提供明確 1.0.0→2.0.0 遷移；未知欄位保留在 legacy_fields，原始檔不覆寫。
- 新增存檔遷移、世界資料完整性測試；CI 接入原始物件互動回歸測試。
- 新增敘事 QA 清單及 STATE_TRANSITION_CONTRACT；新增 world_clock.py，支援 IANA 時區與夏令時間正確推進。
- 建立 62 條咒語與 21 條具名魔藥的部分目錄；沒有補造魔藥配方，通用類別及未核實名稱另行標記。
- 新增霍格華茲制度參考庫：四學院、幽靈、肖像、校規、學生職務、魁地奇與學年節點。
- A09 紅隊複查完成：無已確認 P0，但列出 4 項未解 P1，故維持 BLOCKED。

## 本輪新增工作（來源可追溯性）
- 新增 scripts/build_source_index.py：依 source_registry 的來源 ID，逐條掃描咒語／魔藥目錄所引用的原始專案文件，產生檔案路徑、行號及原文片段索引。
- GitHub Actions 現在會建立 build/catalogue-source-index.json，並與進度快照一併上傳。此索引只證明條目可回到專案保存的來源行，不冒充原著書籍章節／頁碼；找不到的條目明確標為 unresolved。
- 此項先解決「資料庫條目無法快速回到原始專案文件」的問題；原著章節定位、配方核實仍未完成。

## 本輪新增工作（主持流程 smoke test）
- 新增 scripts/simulation_dry_run.py 與 tests/test_simulation_dry_run.py：從空白 SIM 模板建立隔離測試存檔，執行 10 分鐘行動，寫入事件與 NPC 觀察知識，檢查物品持有人、時間線、事件 ID、知識來源，再經 JSON 序列化／反序列化確認狀態可恢復。
- 測試使用 synthetic entity/location，明確不是正典情節、不是玩家存檔，也沒有虛構霍格華茲移動路線。原版物件情境仍由既有 29 項回歸測試獨立驗證。
- GitHub Actions 已加入 dry-run 執行步驟；本次新增測試尚待該次 CI 結果確認。

## 本輪 CI 驗收結果（2026-11-28）
- Agent Review Progress #122：PASS；source-line index 83/83 matched；isolated mechanics dry-run PASS；新版 33 tests PASS；原始物件互動 29 tests PASS；26 JSON 檔驗證通過。
- 來源索引曾發現 Animagus 英文名稱無法命中中文原始條目，已補「阿尼馬格斯」別名後重新執行，83/83 全數命中 repo 內來源行。
- 本次 smoke test 通過僅代表最小機制路徑可運作，不代表完整遊戲引擎或正典資料完整。

## 本輪新增工作（地點資料分組）
- `database/locations.json` 新增來源章節式 spatial_groups，區分城堡公共空間、學院交誼廳、教學專用空間、校園周邊、校外聚落與未分類恢復名稱。
- 六個原先僅有對話恢復來源的地點名稱，補上原始地點索引交叉來源 ID；未知「交誼廳」仍不分類。
- 分組不等於地圖：沒有推導樓層、相鄰、路徑、距離、門禁或耗時；connections 仍空，移動計算仍未達標。
- 新增 validator/test 檢查分組 ID 與來源證據連結；最新 CI 待驗證。

## 本輪新增工作（NPC 資料庫擴充）
- 新增 `database/npc_reference_profiles.json`：40 筆 1991-1992 人物參考檔（17 位教職員、23 位學生），將已知身份／公開資訊與缺漏分開；不是完整全校名冊，也不是 active NPC state。
- 新增 `scripts/build_npc_reference_index.py`：產生 40 人逐名原始文件行號索引；輸出 `build/npc-reference-index.json`，定位只證明專案索引中有對應行。
- 新增 `database/npc_fact_records.json`：22 筆核心人物逐條事實，綁定官方 Wizarding World 補充來源與原始學年索引，並標示時間範圍與主持限制。
- 新增 `database/npc_relationship_reference.json`：9 條公開關係／職務邊、2 個部分群組；不將公開職務當成動態好感或信任。
- source_registry 新增 13 筆 official_supplement 外部來源，與 book_primary_source 明確分層。
- 新增人物索引、人物事實來源、關係端點與 profile-roster 一致性測試；Agent Review Progress #185 PASS：29 JSON 檔驗證、40/40 NPC 來源行定位、37 tests、29 項原始物件互動回歸全部通過。人物事實與關係圖的來源／端點測試通過。

## NPC 資料庫 CI 驗收（2026-11-28）
- Agent Review Progress #185 PASS；Validate simulation data #100 PASS。
- 29 JSON 檔通過；NPC source index 40/40 matched、0 unresolved。
- 新版 37 tests PASS；原始物件互動 29 tests PASS。
- 本輪驗收涵蓋人物參考檔與 roster 一致性、人物來源行定位、22 筆人物 claim 的來源與時間限制、9 條關係邊的端點與證據。
- 以上只驗證參考資料層，不代表已建立活躍 NPC 狀態。

## 仍未解決的主要缺口
1. npc_records 仍為空；1991-1992 參考 roster 不是活躍 NPC 狀態。選定 SIM 年代後，仍須建立核心角色狀態及來源支持的日程／知識。
2. 地點索引已達 29 個名稱，但連接關係、樓層、門禁與耗時仍未知，資料結構補齊不等於地圖完成。
3. 時鐘與課表尚未建立可供正式模擬使用的已核實資料；課表只能在選定學年後按來源建立或明確標 simulation_rule。
4. 咒語／魔藥逐條百科仍不完整；目前 62／21 條是部分索引，原著章節定位與魔藥完整配方仍有缺口。
5. 物件狀態機與正式存檔 adapter 尚未整合；原始 deterministic scenarios 已納入 CI 並通過。
6. A04 尚無完整可執行的時間／移動／NPC 決策引擎；A05 尚未完成逐條來源定位；A01 尚未完成逐事件正典來源追溯。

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
- GitHub Actions #80/#42 通過；25 JSON 檔驗證通過，新版 32 tests 與原始物件互動 29 tests 全部通過，共 61 tests；26 JSON 檔驗證通過。
- A09 獨立紅隊報告位於 docs/agent-reviews/A09-independent-red-team.md；結論 PASS WITH NOTES，仍有 P1 阻擋開局。

- 新增 tests/test_hogwarts_reference.py（3 項測試）；最新 Agent Review Progress #108 已完整執行並通過。


## NPC 資料庫第二輪驗收（Agent Review Progress #201，2026-11-28）
- 29 JSON 檔驗證通過；NPC reference source index 40/40 matched、0 unresolved。
- 新版 38 tests PASS；原始物件互動 29 tests PASS。
- 人物事實庫 32 claims、公開關係／職務圖 13 edges；12 位核心人物的 supplemental evidence 均有來源與時間範圍。
- 本次只驗收參考資料完整性，不表示建立 active NPC state 或完整 NPC autonomy。


## 課程資料庫擴充（2026-11-28）
- 新增 `database/lesson_catalogue_1991-1992.json`：13 門科目，8 門一年級基礎／必修，5 門三年級起選修；含科目範圍、教師、年級門檻、代表性單元、技能、評量與安全限制。
- 新增 13 筆逐科來源登錄；`database/world.json` 與 `database/curriculum/1991-1992.json` 均已掛接。
- 每週時段、課程順序與具體日期仍為 null；此資料庫不冒充完整 timetable。
- 新增 lesson catalogue source/teacher/year-gate tests；最新 CI 尚待驗收。


## 課程資料庫 CI 驗收（Agent Review Progress #219，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 40 tests PASS；原始物件互動 29 tests PASS。
- 13 科目來源、教師 ID、年級門檻與未知課表欄位限制通過測試。
- 仍無已核實週課表／逐堂課日期／移動耗時，不能宣稱正式排課模擬完成。

- 課程目錄新增 8 門科目的教師教學特徵摘要，逐筆綁定教職員來源並限制為部分證據；新增 provenance 測試。


## 教師教學特徵驗收（Agent Review Progress #236，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 41 tests PASS；原始物件互動 29 tests PASS。
- 教師教學特徵來源與範圍限制通過測試；沒有生成虛構課表時間。

## NPC 第三輪擴充（2026-11-28）
- 新增 `database/npc_family_network.json`：34 條家族關係邊，涵蓋 Weasley、Potter／Dursley、Malfoy、Longbottom；親屬節點區分 roster_npc 與 offstage_reference，避免將背景人物錯誤生成活躍角色。
- 新增 5 筆官方補充來源登錄：Weasley family、Sacred Twenty-Eight、Malfoy family、Potter family、Dursley family。
- 新增 `database/npc_behavior_reference.json`：9 位核心 NPC 的來源限制型行為參考；未有來源的目標、恐懼、習慣與衝突反應維持 unknown。
- 新增 `database/npc_knowledge_policy.json`：NPC 知識必須個體化，逐筆記錄來源、取得管道、時間、信心與揭露範圍；新增秘密、傳聞、推論與玩家行動的隔離規則。
- 新增 `tests/test_npc_reference_expansion.py`：7 項測試覆蓋家族圖端點／來源、roster 狀態、行為證據 provenance 與知識隔離欄位。
- 本輪 CI 尚待 GitHub Actions 執行；未通過前不宣稱驗收完成。

### 第三輪首次 CI 紅隊修正（Agent Review Progress #256）
- 測試初次失敗 2 項：Ginny 被錯列為 1991-1992 active roster；Fred／George habits 缺少 claim-level provenance。
- 已依學年時間線將 Ginny 標為 offstage_reference，並為雙胞胎 habits 補來源與時間範圍；無來源的 Draco social_approach 改為 unknown。
- 不掩蓋首次失敗；待後續 CI 重新驗收。

## NPC 知識執行契約與驗收（Agent Review Progress #275，2026-11-28）
- `scripts/state_integrity.py` 現在驗證 NPC knowledge 的 provenance、acquisition channel、knowledge_type、inference_basis、secret disclosure conditions，以及 confidence 0–1 範圍。
- `database/entity_templates.json` 的 knowledge item 欄位與 `database/npc_knowledge_policy.json` 對齊；NPC reference files 已由 `database/npcs.json` 與 `database/world.json` 掛接。
- dry-run fixture 同步補上 direct_observation acquisition channel；測試曾因 fixture 與新契約不一致而失敗，已修正並重新執行。
- Agent Review Progress #275：PASS；33 JSON files validated；新版 50 tests PASS；原始物件互動 29 tests PASS；NPC source index 40/40、catalogue source index 83/83；isolated mechanics dry-run PASS。
- 這是知識欄位與資料驗證層的進展，不代表已建立角色的活躍知識、秘密持有人或完整 NPC 自主生活。

## 1991–1992 世界事件時間線擴充（2026-11-28）
- 新增 `database/world_event_timeline_1991-1992.json`：14 個第一集主線事件節點，使用原著章節級 locator。
- 時間精度分級：已知生日／學年／節慶日期才填 date；其他事件保留 null，order 僅表敘事先後。
- location index 新增 8 個第一集場景名稱，皆標記 chapter-reference-only，未推導樓層、路線或耗時。
- world.json 掛接事件時間線；新增 `tests/test_world_event_timeline.py` 4 項測試，檢查事件 ID／順序、來源與參與者／地點端點、日期精度及 NPC 知識不自動同步。
- CI 待本輪提交觸發後驗收。

### 第一學年事件時間線 CI 驗收（Agent Review Progress #297，2026-11-28）
- 34 JSON files validated；新版 54 tests PASS；原始物件互動 29 tests PASS。
- NPC source index 40/40 matched、0 unresolved；catalogue source index 83/83 matched、0 unresolved。
- isolated mechanics dry-run PASS；事件時間線測試檢查 14 個事件的唯一 ID／順序、來源、參與者、地點端點、日期精度與知識不自動同步。
- 首次測試發現聖誕事件使用未登錄的交誼廳 ID；已改用 roster 中的葛來分多塔交誼廳 ID，並補登霍格華茲特快車場景後重跑通過。
- 本次驗收只證明事件骨架與引用一致，不代表所有事件日期、路線、目擊者及秘密知情者已完整恢復。

### 事件時間線參與者紅隊修正（2026-11-28）
- 自查章節後發現巨怪事件不應列 Quirrell 為女生盥洗室現場參與者，地下最後對峙也不應列 Dumbledore 為現場參與者。
- 已修正兩筆 participants，將地下關卡與 Harry 獨自面對 Quirrell 的階段寫清楚，新增醫療翼醒來後 Harry 與 Dumbledore 談話事件（order 15）。
- 本次為來源閱讀後的人工紅隊修正，待 CI 重新驗收。

### 15 節點事件時間線最終驗收（Agent Review Progress #309，2026-11-28）
- 紅隊修正巨怪事件與地下最後對峙的現場參與者，並新增醫療翼後續談話節點；事件數由 14 擴充至 15。
- Agent Review Progress #309 PASS：34 JSON；新版 54 tests PASS；原始物件互動 29 tests PASS；NPC source index 40/40；catalogue source index 83/83；isolated mechanics dry-run PASS。
- Validate simulation data #151 PASS。
- 仍未解：完整日曆／課表、精確城堡路線、NPC active states、秘密持有人清單及完整離屏自主決策。

## 第四輪：NPC 狀態種子、知識基線與日常節奏框架（2026-11-28）
- 新增 `database/npc_state_bootstrap_1991-1992.json`：為 40 位 roster 人物建立可追溯的初始狀態種子，僅包含自我身分／職務／學院／年級認知；位置、活動、情緒、目標、記憶、關係與個人課表均保持 unknown／空值。
- 明確標記 `reference_seed_not_live_simulation`，不冒稱已建立可玩的 active NPC；scenario start 仍須由實際 SIM 開局設定。
- 新增 `database/npc_knowledge_matrix_1991-1992.json`：40 位 NPC 的 self-only knowledge matrix；跨 NPC 知識授權 0、劇情秘密授權 0。其他資訊只能透過遊戲事件、目擊、對話或文件閱讀逐筆取得。
- 新增 `database/npc_daily_routine_framework.json`：學生／教職員通用活動階段；所有未知鐘點保持 null，不把粉絲推定課表當作正典。
- world.json 與 npcs.json 已掛接三份資料；新增 `tests/test_npc_bootstrap.py`，驗證 roster 覆蓋、知識來源、無虛構位置／課表、無跨 NPC 知識，以及每筆種子可通過 runtime NPC validator。
- CI 待本輪提交觸發後驗收。

### NPC 狀態種子 CI 驗收（Agent Review Progress #331，2026-11-28）
- 37 JSON files validated；新版 60 tests PASS；原始物件互動 29 tests PASS。
- NPC source index 40/40 matched、0 unresolved；catalogue source index 83/83 matched、0 unresolved；mechanics dry-run PASS。
- 第一次測試因測試門檻錯誤要求 staff routine 也至少 5 個階段而失敗；修正為 student 7 phases、staff 3 phases 後，完整測試通過。
- 本輪新增 3 份資料檔及 6 項測試：40 位 NPC 狀態種子、40 人 self-only 知識矩陣、學生／教職員日常節奏框架。
- 這仍是 reference bootstrap，不是 live SIM；位置、私人目標、秘密持有人、個人課表與記憶均未被預填。

## 第五輪：事件驅動 NPC 知識傳播引擎（Agent Review Progress #340，2026-11-28）
- 新增 `scripts/npc_knowledge.py`：`apply_observation` 只寫入明確指定給該 NPC 的感官觀察；不因參與事件就自動取得全部細節。
- 新增 `deliver_report`：一位已持有資訊的 NPC 才能向一位明確對象轉述；接收方只得到 hearsay，不能被標記為已驗證事實；沒有自動群體或傳遞鏈擴散。
- 秘密轉述預設拒絕；必須對該次傳遞明確授權，接收後仍標記 recipient_only，不能自動再轉述。
- 新增 `knowledge_access` 敘事閘門，區分來源知識、傳聞、推論／信念、受限秘密與未知。
- 新增 `engine/NPC_KNOWLEDGE_ENGINE.md` 執行契約與 8 項測試。
- Agent Review Progress #340 PASS：37 JSON；新版 69 tests PASS；原始物件互動 29 tests PASS；NPC 40/40、catalogue 83/83 source index；mechanics dry-run PASS。Validate simulation data #163 PASS。
- 限制：尚未自動計算視線、聲音、距離與注意力；上游場景引擎必須提供每位 NPC 的實際 perception list。秘密持有人名單仍未建立。

## 第六輪：NPC 日程解析器（Agent Review Progress #347，2026-11-28）
- 新增 `scripts/npc_scheduler.py`：僅解析已明確配置且有允許來源狀態的個別日程；空日程或 unverified entry 回傳 unknown，不把「沒排課」當成「有空」。
- 支援 once／daily／weekly recurrence 與日期例外；只有 schedule entry 明確提供 location_id 才回傳位置。
- 同優先級時段重疊回傳 conflict，不任意選一項；不支援跨午夜班次，移動可達性仍待 location graph。
- 新增 `engine/NPC_SCHEDULER.md` 與 8 項測試。
- Agent Review Progress #347 PASS：37 JSON；新版 77 tests PASS；原始物件互動 29 tests PASS；NPC 40/40、catalogue 83/83 source index；mechanics dry-run PASS。Validate simulation data #165 PASS。
- 因 40 位 NPC 的個人 schedule 仍是空陣列，這個解析器目前只驗證排程機制，沒有生成任何人的虛構課表。


## 第十四輪：NPC 場景感知解析器（2026-11-28）
- 新增 `scripts/scene_perception.py`：將逐 NPC 明確感官證據整理為可傳入 `apply_observation` 的 claims；視覺要求視線明確暢通且無遮蔽，聽覺要求可聽見且無聲音遮蔽，兩者都要求注意力與時間重疊明確成立。
- 所有缺失、unknown、false 或不合法的感知條件均 fail-closed；事件 participants、相同地點、距離猜測不會授予知識。
- 新增 `engine/SCENE_PERCEPTION.md` 與 11 項初始測試；此解析器不計算幾何視線、聲學傳播、距離、注意力或遮蔽物，只驗證上游明確提供的證據。
- 新增的 1991-1992 roster 仍沒有個別位置與場景座標，因此本輪沒有替任何 NPC 生成實際 perception record，也沒有啟動 NPC live state。
- **CI 驗收完成：** Agent Review Progress #367 PASS；Validate simulation data #175 PASS。37 個 JSON 檔驗證通過；新版 unittest 91 tests PASS；原始物件互動 29 tests PASS；NPC source index 40/40、catalogue source index 83/83；isolated mechanics dry-run PASS。
- 新增 14 項場景感知測試（含與知識事件引擎整合），確認 unknown／遮蔽／注意力不足時不會寫入知識。這是明確 evidence gate 的驗收，不是幾何或聲學模擬。
- **A03 維持 PASS WITH NOTES；A09 開局裁決維持 BLOCKED。** 缺少可計算位置圖與上游真實感知證據，故仍未替任何正典 NPC 生成自動目擊紀錄。


## 第十五輪：NPC 受約束行動規劃器（2026-11-28）
- 新增 `scripts/npc_action_planner.py`：從明確提供的候選行動中，選出同時符合 NPC 已記錄目標、目前 schedule_id、時段、位置、知識與前置條件者。
- unknown／conflict 日程一律阻擋；不把未排程當成自由時間。候選目標必須已存在 NPC long_term_goals／short_term_goals；不允許行動規劃器自行創造私人目標。
- 每個前置條件必須明確為 satisfied 且附 evidence_id／source_id／source_event_id；行動本身須使用可信 source_status，verified／canon_confirmed 還須附 source_ids。
- 最高 priority 平手回傳 conflict；規劃器只輸出 plan，不推進時間、不建立事件、不改動 NPC 或物品。
- 新增 `engine/NPC_ACTION_PLANNER.md` 與 15 項測試；測試涵蓋未知日程、時間窗、目標、證據、位置、知識、來源狀態、優先權衝突及無副作用。
- **CI 驗收完成：** Agent Review Progress #391 PASS、Validate simulation data #186 PASS。37 個 JSON 檔驗證通過；新版 unittest 107 tests PASS；原始物件互動 29 tests PASS；NPC source index 40/40、catalogue source index 83/83；isolated mechanics dry-run PASS。
- 16 項行動規劃測試涵蓋 schedule／goal／location／knowledge／evidence／source status／priority conflict／純函式無副作用。
- **A03 維持 PASS WITH NOTES；A09 開局仍 BLOCKED。** 目前 roster 沒有完整 active goals、日程與位置，故沒有任何正典 NPC 被賦予自主行動；本輪建立的是決策閘門，不是完整離屏自主生活。


## 第十六輪：來源受限的地點導航引擎（2026-11-28）
- 實際盤點 `database/locations.json`：38 個地點、7 個空間群組、0 條 connections；因此不可能誠實地計算目前霍格華茲的任何兩點路線。
- 對照 `original/global/hogwarts/locations.md`：它提供地點分類與部分入口描述，但未提供可重建的逐點樓層圖、完整相鄰關係或移動耗時。未把群組分類轉成虛構路線。
- 新增 `scripts/location_navigation.py`：以有向圖 Dijkstra 找最短時間路徑；只接受明確標記的可信邊，且每條邊都必須有 source/rule ID。移動樓梯未確認對齊、門禁未知／未授權、通道封閉或未驗證時拒絕通行；不自動補反向邊。
- 新增 `scripts/audit_location_graph.py`、`engine/LOCATION_NAVIGATION.md` 與導航測試，包含最短路徑、方向性、未知路線、門禁、封閉通道、移動樓梯與來源缺失。
- 加入來源登錄 `SRC-SIM-LOCATION-ROUTE-RULES`，明確區分模擬器路線規則與正典地圖來源。
- **CI 驗收完成：** Agent Review Progress #443 PASS；Validate simulation data #210 PASS。38 個 JSON 檔通過；新版 unittest 125 tests PASS；原始物件互動 29 tests PASS；9 條地點證據通過；NPC source index 40/40、catalogue source index 83/83；isolated mechanics dry-run PASS。
- 地點圖稽核輸出 38 nodes、0 edges、0 usable edges，route_graph_ready=false；此結果符合現有來源資料，不以零邊假裝已完成路線圖。
- **A03 維持 PASS WITH NOTES；A09 開局仍 BLOCKED。** 目前沒有逐條原著定位的可用路線，沒有添加推測的樓層、走廊、門或移動時間。


## 第十七輪：位置證據資料庫與二手地圖隔離（2026-11-28）
- 外部研究核對：Harry Potter Lexicon 說明霍格華茲不存在可完整固定的靜態平面圖；其 Atlas 樓層圖是根據書中細節與建築慣例所作的研究重建，明確不是 canon map。來源已登錄為 secondary_reference，不能直接授權路線。
- 新增 `database/location_evidence_records.json`：9 條位置線索，涵蓋入口大廳／大廳相對位置、入口樓梯、魔藥學地牢通道、廚房與赫夫帕夫交誼廳入口、史萊哲林可能連通關係、大廳前室、變動樓梯、醫療翼年份變化及地圖可靠度限制。
- 所有 9 條均標記 `route_usable=false`；保留二手來源性質與時間範圍，尤其不把跨學年資訊直接套入 1991-1992。
- 新增 6 筆 HP Lexicon secondary source registry records，並把 location evidence 檔掛入 world references。
- 新增 `scripts/validate_location_evidence.py` 與 4 項測試，檢查 claim ID、地點 ID、來源 ID、時間範圍及「二手來源不能直接建立 canon route」規則。
- CI 新增位置圖稽核與地點證據驗證步驟；本輪新增測試及驗收待 CI。
- **核心缺口仍在：** 38 個節點、0 條可用路線。研究線索已整理，但不會為了看起來完整而把粉絲重建地圖抄成正典。


## 第十八輪：九項位置線索原著章節定位稽核（2026-11-28）
- 逐條追查既有 9 筆 location evidence：PS7（入口大廳／大廳基本空間）、PS8（142 階梯與動態空間限制）、GOF17（入口大廳樓梯／大廳後方小前室）、GOF21（廚房方向的下行樓梯）、CS13 與 OP32（醫療翼後續年份位置線索）。
- 加入 Rowling 官方補充〈Hufflepuff Common Room〉，確認廚房與赫夫帕夫交誼廳入口位於同一走廊；這是作者補充，不偽裝成原著章節。
- 重要區分：PS8 只能支持城堡樓梯動態特徵與魔藥學地牢背景，不能單獨證明「入口大廳某門直達魔藥學教室」；史萊哲林交誼廳連通仍無原著章節定位；PS7 的一年級等候室與 GOF17 的大廳後方小前室尚未證明是同一空間。
- 新增 database/location_primary_locator_audit.json、scripts/validate_location_primary_locator_audit.py 與 6 項測試；CI 新增 locator audit 驗證。所有 9 筆 primary_text_checked=false、route_authorized=false，章節定位只代表找到候選章節，不代表已完成逐字原著核對。
- 後續年份（GOF／CS／OP）只作空間描述旁證，不會回填成 1991–1992 的已知位置；醫療翼樓層尤其保留年份界線。
- **CI 驗收完成：** Agent Review Progress #468 PASS、Validate simulation data #226 PASS；39 個 JSON 檔驗證通過；新版 131 tests PASS、原始物件互動 29 tests PASS；locator audit 9/9 通過；NPC source index 40/40、catalogue source index 83/83；mechanics dry-run PASS。\n- 地點圖仍為 38 nodes、0 usable edges；本輪改善章節定位與防止錯誤升格，並未解除路線圖 P1。開局維持 BLOCKED。

 
## 第十九輪：原著文本逐段檢視與空間關係資料層（2026-11-28）
- 直接檢視《神秘的魔法石》PS7、PS8、《火盃的考驗》GF17、GF21，以及《消失的密室》CS12 原著文本。定位 audit 現在 7/9 條具 primary-text inspection 記錄；其餘醫療翼樓層差異仍是跨年份推論，地圖重建可靠度是方法論，不偽裝成已核實原著位置。
- 修正 LOC-EV-003：PS8 只證明魔藥學課在地牢，不證明入口大廳有特定門直通魔藥學教室。修正 LOC-EV-004：GF17/GF21 支持四年級入口大廳門、下行樓梯與廚房走廊；Rowling 補充才支持赫夫帕夫入口與廚房共用走廊。
- 修正 LOC-EV-005：CS12 直接描述史萊哲林交誼廳位於地下地牢通道、入口藏在石牆；不代表入口大廳直通，也不代表 1991–1992 已驗證路線。
- 將 PS7 新生等候室、GF17 大廳後方小前室、GF21 廚房走廊、PS8 地牢區域拆成四個獨立空間節點；地點節點由 38 增至 42。
- 新增 database/location_spatial_relations.json，8 條有向／場景關係，分別保留 1991–1992、1992–1993、1994–1995 或未定年份的作者補充範圍。這是空間證據層，不是導航 connections；所有 travel_time_minutes、coordinates 均為 null，route_authorized=false。
- 新增 spatial relation validator 與 7 項測試；primary locator validator 現在要求實際文本檢視紀錄與限制說明；CI 加入空間關係驗證與 artifact。
- **CI 驗收完成：** Agent Review Progress #520 PASS、Validate simulation data #252 PASS；40 個 JSON 檔通過；新版 unittest 139 tests PASS、原始物件互動 29 tests PASS；位置證據 9/9、原著章節 audit 9/9（8/9 直接檢視原著文本）、空間關係 8/8；NPC source index 40/40、catalogue source index 83/83；isolated mechanics dry-run PASS。
- 地點圖 42 nodes、0 edges、0 usable edges。空間關係 8 條已納入 world references，但不是導航邊；沒有任何旅行時間或座標被虛構。

 
## 第二十輪：學年隔離的空間證據解析器（2026-11-28）
- 新增 scripts/location_spatial_resolver.py，依 simulation school_year 過濾空間關係；1991–1992 不會看到 1994–1995 的廚房入口下行路線或大廳前室場景，1992–1993 的史萊哲林地牢描述也不會回填到第一學年。
- 未定年份的 Rowling 作者補充只以 undated_source_not_year_confirmed 標示，不冒充某學年已核實的當前狀態。
- Resolver 只回傳來源化空間證據，不產生導航 edge、移動事件、座標、通行授權或 travel time。
- 新增 engine/LOCATION_SPATIAL_RELATIONS.md 與 6 項測試，驗證學年隔離、端點方向、未定年份與 no-route side effect。
- CI 新增 resolver script 變更觸發路徑，並把 1991–1992 空間證據解析整合進 isolated mechanics dry-run；dry-run 斷言 PS7／PS8 三條關係可用、後續學年 GF／CS 關係不得洩漏，resolver 不建立任何 navigation edge。
- **CI 驗收完成：** Agent Review Progress #543 PASS、Validate simulation data #265 PASS；40 JSON、145 tests、29 原始物件互動回歸通過；定位 9/9（8/9 直接檢視原著文本）、空間關係 8/8；NPC 40/40、catalogue 83/83；isolated dry-run PASS，空間年份隔離 PASS。

 
## 第二十一輪：PS7 新生入校場景的日期限定路線（2026-11-28）
- 根據 PS7 原著明確描寫的動線，新增兩條有向路線邊：Entrance Hall → first_year_waiting_chamber → Great Hall。兩邊只適用 1991-09-01，不擅自延伸到整個 1991–1992 學年，也不推定反向通行。
- 每段 1 分鐘明確標記為 simulation_rule 估時，並要求 duration_source_status 與 duration_note；不是原著旅行時間。路線邊同時綁定 PS7 場景 evidence relation 與模擬規則來源。
- 導航引擎新增 simulation_date 閘門；未提供日期或日期不符時，日期限定邊不可用。稽核 CLI 支援 --date，CI 同時跑一般圖稽核與 1991-09-01 特定稽核。
- dry-run 現在實際查詢入口大廳到大廳路線：1991-09-01 得到兩段路徑、總估時 2 分鐘；1991-09-02 必須回傳 no_verified_route。
- **CI 驗收完成：** Agent Review Progress #576 PASS、Validate simulation data #282 PASS；40 JSON、150 tests、29 原始物件互動回歸通過；位置 evidence 9/9、locator audit 9/9（8/9 直接檢視原著文本）、spatial relations 8/8；NPC 40/40、catalogue 83/83；dry-run PASS。
- 一般未指定日期時，42 nodes、2 edges、0 usable edges；指定 1991-09-01 時，2 usable edges、route_graph_ready=true。這是第一個有明確日期證據的局部路線，不代表完整城堡地圖。

 
## 第二十二輪：導航邊證據對齊驗證（2026-11-28）
- 新增 scripts/validate_location_routes.py：逐條驗證 navigation connection 的 source IDs、edge ID 唯一性、起終點方向、evidence_relation_id、valid_dates、valid_school_years、duration_source_status 與 duration_note。
- 路線學年範圍必須是 spatial relation 證據範圍的子集；未定年份的作者補充不能授權任何 route edge；simulation_rule 路線必須明確引用 SRC-SIM-LOCATION-ROUTE-RULES。
- 新增 7 項 route evidence 測試並納入 CI；新增文件說明導航邊與空間證據的雙重驗證。
- **CI 驗收完成：** Agent Review Progress #592 PASS、Validate simulation data #291 PASS；40 JSON、157 tests、29 原始物件互動回歸通過；locator 9/9（8/9 直接文本檢視）、spatial relations 8/8、navigation route evidence 2/2；dry-run PASS。
- 一般圖稽核 42 nodes、2 edges、0 usable；指定 1991-09-01 時 2 usable edges、route_graph_ready=true；入口至大廳路線總估時 2 分鐘，明確為 simulation_rule，不是 canon time。

 
## 第二十三輪：PS7 葛來分多塔肖像入口與場景授權（2026-11-28）
- 直接回查 PS7 排序晚宴後的移動段落：新生跟隨 Percy 離開 Great Hall、上大理石樓梯、經過多段走廊／樓梯與隱藏門，抵達胖女士肖像；Percy 提供密碼，肖像打開後進入葛來分多交誼廳。
- 新增 gryffindor_portrait_entrance 節點與兩條空間關係：Great Hall → 肖像入口的場景路徑序列；肖像入口 → Gryffindor Tower 的密碼門入口。
- 新增兩條 1991-09-01 日期限定 route edges。多段樓梯／走廊估時 10 分鐘；肖像通過估時 1 分鐘。兩者都是 simulation_rule estimate，非原著旅行時間。密碼授權只限 PS7 該場景 Percy 已提供密碼，不會對其他時間或角色自動授權。
- 空間關係 validator 新增密碼入口規格；route validator 新增 access_granted 與 evidence relation access_controlled 的對齊測試。導航 edge 總數由 2 增至 4。
- **CI 驗收完成：** Agent Review Progress #623 PASS、Validate simulation data #307 PASS；40 JSON、162 tests、29 原始物件互動回歸通過；位置證據 9/9、locator 9/9（8/9 直接文本檢視）、spatial relations 10/10、navigation routes 4/4；dry-run PASS。
- 一般圖 43 nodes、4 edges、0 usable；指定 1991-09-01 時 4 usable edges。入口大廳至大廳 2 分鐘；大廳至葛來分多塔 11 分鐘。這仍是單一入校日局部路線，不是完整城堡地圖。

 
## 第二十四輪：PS7 黑湖至葛來分多塔完整入校序列（2026-11-28）
- 依 PS7 原著第七章完整場景順序，新增五個空間節點：黑湖登船岸邊、地下港口、城堡陰影草地、正門石階、橡木正門；新增 LOC-EV-010 與原著定位 audit。
- 新增五條空間關係與五條日期限定路線邊，接續既有 Entrance Hall → 新生等候室 → Great Hall → 葛來分多肖像入口 → Gryffindor Tower 路線。全路徑只適用 1991-09-01。
- 路線時間估計分段 5+2+1+1+1+1+1+10+1 = 23 分鐘；全部標記 simulation_rule，原著只支持先後與地點序列，不提供分鐘數、座標或精確中間路徑。
- 地點索引 48 nodes、9 edges；新增 relation 後 15 條 spatial relations；route validator 對齊所有 9 條 edges 的來源、方向、年份與估時規則。
- **CI 驗收完成：** Agent Review Progress #664 PASS、Validate simulation data #326 PASS；40 JSON、164 tests、29 原始物件互動回歸通過；location evidence 10/10、locator audit 10/10（9/10 直接文本檢視）、spatial relations 15/15、route evidence 9/9；dry-run full PS7 arrival route PASS。
- 一般未指定日期時 0 usable edges；1991-09-01 時 9 usable edges、route_graph_ready=true。這是一段完整入校日場景路線，不是可供全年自由導航的城堡地圖。

 
## 第二十五輪：PS7 開場場景時間線與 NPC 知識橋接（2026-11-28）
- 新增 database/scene_timeline_1991-09-01.json，將 PS7 新生入校、乘船、地下港口、正門、入口大廳、等候室、分院／晚宴、葛來分多肖像密碼入口整理成 8 個有序事件。
- 只記錄原著明確出現的 NPC IDs；群體名單明確標記 incomplete。時間順序可知，但 exact_clock_time、timestamp、duration 全部 null；scene presence 不等於 persistent current location。
- 新增兩項知識事件：Harry 直接觀察到高桌上一名鉤鼻教師注視自己（不自動識別姓名）；Percy 以一對一方式告訴 Harry 該教師是 Snape、教授魔藥學並任史萊哲林院長。
- 新增 scripts/scene_knowledge_bridge.py：建立 ephemeral knowledge snapshot；Percy 必須有來源化 prior knowledge 才能報告；Harry 的接收紀錄標記 hearsay 並要求歸因；不向 Ron 或其他新生群發、不做傳遞擴散、不建立 persistent state。
- 新增 scene timeline validator、知識橋接測試與 engine/OPENING_SCENE_TIMELINE.md；dry-run 已執行橋接並確認一對一 hearsay。
- **CI 驗收完成：** Agent Review Progress #694 PASS、Validate simulation data #343 PASS；40 JSON、178 tests、29 原始物件互動回歸通過；timeline 8 events、locator 10/10（9/10 直接文本檢視）、spatial 15/15、route 9/9；full PS7 route 與 scene knowledge bridge dry-run PASS。
- 目前仍是 scene reference + ephemeral knowledge snapshot，沒有把任何 NPC 變成持續運作的 live active state；開局仍受 A09 gate 管制。

 
## 第二十六輪：咒語與魔藥原著定位補強（2026-11-28）
- 直接檢視 PS8、PS9、PS10：Alohomora（PS9）只確認能開啟該場景中的上鎖門；Wingardium Leviosa（PS10）確認為一年級課堂教授的物件懸浮咒，保留發音與揮杖要求，不推定重量上限或精細操控能力。
- Cure for Boils（PS8）只補入明示材料 dried nettles、snake fangs、horned slugs、porcupine quills；另記錄稱量、研磨、燉煮及「先移離火源再加 porcupine quills」順序限制。method_steps 仍空白，完整配方仍未知。
- Draught of Living Death（PS8）只補入明示 powdered root of asphodel 與 infusion of wormwood；沒有份量、火候或完整步驟。
- 更新 potion_system partial_recipe_contract，禁止把部分材料與觀察操作拼成完整配方；更新 spell／potion source_locator 與 first-year 課堂脈絡。
- **CI 驗收完成：** Agent Review Progress #715 PASS、Validate simulation data #353 PASS；41 JSON、183 tests、29 原始物件互動回歸通過；magic catalogue locator tests PASS；完整 PS7 入校路線與場景知識 bridge dry-run PASS。
- A05 仍 FAIL：62 條咒語與 21 條魔藥多數尚未逐項核對，只有 2 條咒語與 2 條魔藥記錄有原著章節定位；魔藥仍沒有完整配方。

 
## 第二十七輪：一年級魔法課程與原著條目交叉索引（2026-11-28）
- 將 Wingardium Leviosa（PS10）連結至 Flitwick 的一年級符咒學實作課，日期精度為 1991-10-31；Alohomora（PS9）保留為 Hermione 在場景中的施法，不誤標為課堂教學。
- 將 Cure for Boils（PS8）連結至 Snape 的一年級實作課；Draught of Living Death（PS8）只連結為教師理論講解。PS8 日期僅知開學第一週，沒有創造精確上課日期／時間。
- lesson_catalogue 新增 primary_text_lesson_evidence，測試驗證 teacher_id、source_id、entity_id 與魔法目錄互相對應。
- 本輪 CI 待最後提交驗收；魔藥完整配方仍未知。

 
## 第二十八輪：第二集四項咒語原著定位（2026-11-28）
- 直接檢視 CoS11《The Dueling Club》：Expelliarmus（繳械）、Tarantallegra（雙腿跳舞）、Finite Incantatem（停止該舞蹈效果）；另檢視 CoS16 的 Lumos（魔杖照明）。
- 為四筆咒語新增 primary source locator、inspection note、檢視本限制與 1992–1993 場景脈絡；效果描述只限原著直接展示的範圍。
- 咒語目錄目前 6/62 有 primary locator；魔藥目錄 2/21 有 primary locator。其他條目仍維持 partially_verified，未自行補造。
- CI #737／#365 PASS：41 JSON、184 tests、29 原始物件互動回歸通過。

 
## 第二十九輪：空間證據分層與 CI 回歸修正（2026-11-28）
- 新增四個原著明確描述的空間節點：新生分院前等候室、大廳後方小前室、廚房與赫夫帕夫入口共用走廊、地牢區域；節點不附座標、樓層或導航連線。
- 修正 LOC-EV-003：PS8 只支持魔藥課位於某個地牢，不支持入口大廳到魔藥學教室的直接路線。
- 修正 LOC-EV-004：拆開 PS4 的入口大廳下降路徑、廚房入口與 Rowling 對赫夫帕夫入口共用走廊的補充；不把 1994–1995 場景當成 1991–1992 可用路線。
- 修正 LOC-EV-006：Great Hall 後方小前室與 PS7 新生等候室保留為兩個不同空間，未合併。
- LOC-EV-005 補上 CoS12 的史萊哲林交誼廳地下空間定位，僅適用 1992–1993；不推定入口大廳直通。
- 新增 8 條 source-backed spatial relations、空間關係驗證器與 7 項測試；locator audit validator 現在要求每一筆直接檢視聲明都有來源 URL、章節定位、檢視依據與檢視限制。
- CI #747 發現既有魔藥 locator 測試門檻與資料庫實況不一致：測試要求至少 6 筆，但目前只有兩筆有原著定位（Cure for Boils、Draught of Living Death）。未降低資料標準或偽造定位；將測試改為精確要求這兩筆，並保留 19/21 未定位缺口。
- **CI 驗收完成：** Agent Review Progress #753 PASS、Validate simulation data #373 PASS；41 JSON、184 tests、29 原始物件互動回歸通過；位置證據 10/10、原著 locator audit 10/10（9/10 直接檢視）、spatial relations 15/15、navigation edges 9/9；NPC source index 40/40、catalogue source index 83/83；PS7 完整入校路線 dry-run 23 分鐘 PASS，日期限定 1991-09-01。一般日期仍 0 usable edges，本輪未新增導航邊。\n- A05 仍未通過：魔藥目錄 21 筆僅 2 筆有原著定位，完整配方仍未知；A09 仍 BLOCKED：沒有 live active NPC 狀態與全年可用的完整城堡路線。


## 第三十輪：開場場景主持資料包編譯器（2026-12-03）
- 新增 `scripts/build_host_scene_context.py`：把 1991-09-01 的 PS7 八事件時間線、40 位 NPC 參考人物檔、48 個地點索引與既有知識橋接編譯成逐事件主持資料包。
- 每個事件只列出原著場景明確點名的 NPC；人物位置只記為該事件結束時的場景位置，並綁定該 event_id，不建立持續性 current_location。
- 知識快照只累積至當前事件，避免提前取得後續事件資訊；Percy 對 Harry 的一對一報告保留 hearsay，不向 Ron 或其他新生擴散。
- 未知精確時間、事件耗時、個人課表、私人目標、私人秘密及未逐名列出的學生群體均維持 null／unknown／incomplete。
- 新增 `engine/HOST_SCENE_CONTEXT.md`、`tests/test_host_scene_context.py`（9 項測試），並將編譯器與 JSON 產物納入 Agent Review Progress workflow。
- CI #762 PASS、Validate simulation data #377 PASS：41 JSON files validated；新版 193 tests PASS；原始物件互動 29 tests PASS；位置證據 10/10、空間關係 15/15、導航邊 9/9、開場事件 8/8；host-context compiler step PASS；完整 PS7 route 與既有 mechanics dry-run PASS。
- **範圍裁決：** 1991-09-01 入校場景已具備可供主持查詢的來源化資料包；此成果不等於建立 40 位 NPC 的持續性活躍狀態，也不解除全年日程、離屏自主決策、完整地圖、百科逐條核對與長時間存檔恢復等阻擋。完整長期模擬仍 BLOCKED。


## 第三十一輪：魔法目錄官方補充來源分層（2026-12-03）
- 在 `database/source_registry.json` 登錄 8 筆 Wizarding World 官方魔法百科補充來源，並掛接到相應咒語目錄條目。
- 新增 `official_supplement_evidence` 與官方書籍出現清單；明確限制為高層次效果／作品出現資訊，不等於原著章節定位，不代表角色已學會或具備熟練度。
- 保持既有 6/62 咒語與 2/21 魔藥的 primary-text chapter locator 數量不變；不將官方補充資料升格成直接檢視原著。
- 新增官方補充來源分層測試。CI Agent Review Progress #772 PASS、Validate simulation data #381 PASS：41 JSON、194 新版 tests、29 原始物件回歸；catalogue source index 83/83 matched。
- **範圍裁決：** 魔法目錄的官方交叉來源更完整，但逐條原著章節定位仍未完成；不解除 A05 的完整百科阻擋。完整長期模擬仍 BLOCKED。


## 第三十二輪：NPC 官方人物來源與社交關係補強（2026-12-03）
- 40 位 1991-1992 參考 NPC 中，30 位已在 profile 與 roster 同步連結官方人物資料；其餘 10 位維持原始來源／未核實狀態，不以猜測補齊。
- 官方補充資料只支援公開人物概況；較晚年級職務、後續事件、私人目標、秘密與 1991-1992 即時位置不得回填為當前狀態。
- 公開關係網由 13 條增至 17 條，新增 Seamus–Dean 及 Alicia 與 Katie／Angelina／Oliver 的來源化友誼邊；未建立好感、信任或戀愛分數。
- 1991-1992 roster 的 30 筆官方 source IDs 已同步至人物參考檔；測試檢查 profile／roster／source_registry 一致性。
- CI #809 PASS、Validate simulation data #393 PASS：42 JSON、204 新版 tests、29 原始物件回歸；來源索引 83/83 matched。
- **範圍裁決：** NPC 公開人物與社交參考更完整，但仍未建立 active state、完整私人關係、個人日程或離屏自主生活。

## 第三十三輪：有界 NPC 自主行動協定（2026-12-03）
- 新增 `database/npc_autonomy_policy.json`、`engine/NPC_AUTONOMY_PROTOCOL.md` 與 `scripts/validate_npc_autonomy_policy.py`。
- 將行動來源分為 canon_confirmed、inference、simulation_rule、player_directed。場景內 inference 預設 ephemeral，不得建立私人秘密、長期私人目標、知識傳播或不可逆世界事件。
- simulation_rule 必須在個別 SIM 明確啟用並具 rule_id；未知位置、未知課表、未知門禁維持 unknown／fail-closed。
- 更新 NPC action planner 文件，明確區分「當前場景短期反應」與「需要來源及完整前置條件的持久行動」。
- CI #809 PASS：有界自主政策 validator PASS、開場場景主持資料包編譯 PASS、42 JSON、204 新版 tests、29 原始物件回歸。
- **範圍裁決：** 此協定讓主持者可在有證據的當前場景中呈現 NPC 短期自主反應；不會建立 live NPC states，也不會補造完整課表、秘密或離屏位置。完整長期模擬仍 BLOCKED。


## 第三十四輪：SIM-local NPC 初始化與世界時鐘 runtime（2026-12-03）
- 新增 `scripts/simulation_runtime.py`：以 2.0.0 SIM template、1991-1992 roster 與 NPC bootstrap 建立獨立存檔，將 40 筆參考 NPC 實例化為 SIM-local active records。
- 初始化必須提供 SIM ID、玩家角色名稱及玩家自訂世界日期時間；精確鐘點明確標記 `player_custom`，不冒充原著時間。時鐘限於 1991-09-01 至 1992-08-31。
- NPC 位置、活動、個人課表、私人目標、記憶與動態關係仍保留 unknown／空集合；不完整 roster 不代表全校人口完整。
- 新增 deterministic clock advance：逐位 NPC 評估已明確登錄的課表；沒有課表回傳 unknown；課表地點與目前位置不一致時阻擋移動，不瞬移。
- 每次初始化／時鐘推進都寫入唯一的非劇情系統事件；SIM JSON round-trip 後仍可繼續推進。
- SIM template 增加 simulation_context；新增 `engine/SIM_RUNTIME.md`、12 項 runtime 測試及 CI 專項測試步驟。
- 存檔寫入使用 exclusive create；若目標檔已存在即拒絕，避免覆寫其他 SIM 或玩家存檔。
- **CI 驗收：** Agent Review Progress #822 PASS；42 JSON、216 新版 tests PASS、29 原始物件回歸 PASS；SIM runtime 專項 12 tests PASS；有界自主政策 validator PASS。
- **範圍裁決：** SIM-local NPC records 與可持續時鐘已建立；但沒有自動補出個人課表、目標、離屏位置或跨地點移動。長期 NPC 自主生活、來源化日程、事件執行器與完整存檔恢復壓力測試仍 BLOCKED。


## 第三十五輪：SIM-local 模擬規則啟用閘門（2026-12-03）
- 紅隊複查發現 NPC scheduler 雖將 `simulation_rule` 列為可接受來源，卻未驗證該規則是否已由當前 SIM 明確啟用；這會讓僅存放於 NPC schedule 的規則直接生效，違反 autonomy policy 的 `requires_sim_activation`。
- 修正 `evaluate_npc_schedule`：模擬規則必須同時提供 `rule_id`，且該 ID 必須存在於當前存檔 `simulation_context.active_simulation_rules`；缺少 ID 或未啟用時回傳 unknown 並記錄 rejected reason。
- `advance_simulation` 現在只把當前 SIM 的啟用規則 ID 傳入解析器；不會跨 SIM 共用啟用狀態。
- 新增解析器測試：未啟用規則、缺少 rule_id、已啟用規則、衝突規則；新增 runtime 整合測試驗證存檔啟用閘門。
- 此修正不新增任何正典課表或 NPC 私人行程；40 位 NPC 的未知日程仍維持 unknown。下一個 P1 仍是來源化個人日程資料、可計算移動路線與離屏行動執行器。
- CI 結果待本輪提交後實際執行；在 workflow 通過前不標記驗收完成。
