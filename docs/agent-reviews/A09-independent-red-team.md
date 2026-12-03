# A09 獨立紅隊複查：第一輪修正

- 日期：2026-11-28
- 複查基準：development/agent-review-system，HEAD 77b9c24a9bd7ed37d741a13d8d3cb840725429bb
- CI：GitHub Actions Agent Review Progress #80 PASS；Validate simulation data #42 PASS
- 測試：新版 23 tests PASS；原始物件互動回歸 29 tests PASS；共 52 tests
- 結論：PASS WITH NOTES；無已確認 P0，但仍有多項 P1 未完成，因此不核准開局。

## 獨立檢查範圍
重新檢視 scripts/validate_data.py、scripts/state_integrity.py、scripts/migrate_save.py、tests/test_*.py、database/source_registry.json、database/locations.json、database/npcs.json、database/rosters/1991-1992.json、database/curriculum/1991-1992.json、database/spell_catalogue.json、database/potion_catalogue.json、engine/STATE_TRANSITION_CONTRACT.md、.github/workflows/agent-progress.yml 及原始物件互動測試。

## 已確認修正有效
1. CI 實際執行資料驗證、Agent 進度驗證、23 個新測試及 29 個原始物件互動測試，全部通過。
2. 存檔遷移明確限定 1.0.0→2.0.0，原始檔不覆寫；舊版未知 player、top-level、world_clock 欄位保留在 legacy_fields。
3. NPC 知識來源、推論依據、秘密揭露條件、記憶來源與日程衝突已有可執行驗證函式。
4. 物件數量拒絕 bool／NaN，行動耗時要求非負整數並檢查起訖時間。
5. 1991-1992 參考名冊與課程資料分離於 active save；未核實姓名與任課資訊保留 unverified/null。
6. 29 個地點名稱已有空間圖欄位；未知樓層、路線與耗時仍維持 null，不虛構地圖。
7. 咒語 62 條、具名魔藥 21 條已建立逐項索引；來源引用通過驗證，未補造魔藥配方。
8. 原始物件互動測試 29 項持續通過。

## 仍未解決缺陷

### RT-A09-01｜P1｜NPC reference roster 尚未形成可直接運作的 NPC 狀態
- 證據：database/npcs.json 的 npc_records 仍為空；1991-1992 roster 只是參考名單，角色性格、秘密、行程與知識仍需逐人來源。
- 影響：主持者若未先選定年代及載入角色狀態，仍可能臨場生成 NPC 細節。
- 修正：選定 SIM 年代後，建立核心 NPC 的 active-state fixture；只填來源支持的欄位，未知保留 null。

### RT-A09-02｜P1｜地點資料仍不足以計算移動
- 證據：29 個地點的 connections 目前仍空，level、travel_time_estimate_minutes 等未核實。
- 影響：可識別地點但不能可靠計算路線、移動耗時、門禁及 NPC 抵達時間。
- 修正：依原著／可靠地圖資料逐區補連接；無法核實時標 simulation_rule，並對移動建立人工 dry-run。

### RT-A09-03｜P1｜魔法百科仍為部分索引，未達完整
- 證據：spell_catalogue 62 條來自專案原始部分索引；potion_catalogue 21 條，完整配方未恢復且 source_locator 多為 null。
- 影響：未列出的咒語、反制、藥劑材料及步驟仍可能在主持時被遺漏或臨場猜測。
- 修正：逐條核對書籍／官方來源定位，擴充別名、反制、前置與限制；魔藥只在來源提供時補配方。

### RT-A09-04｜P1｜目前狀態檢查器不是完整模擬執行引擎
- 證據：scripts/state_integrity.py 驗證狀態不變條件，但不負責世界時間推進、路徑規劃、NPC 決策、課表排程或關係因果計算。
- 影響：CI 綠燈只能證明資料與規則樣本符合檢查，不能證明每回合主持品質。
- 修正：維持「主持規則＋資料檢查器」的明確定位；完成端到端 dry-run，記錄時間、移動、NPC、物件及存檔恢復。

### RT-A09-05｜P2｜正典主張尚未逐條連到原著章節
- 證據：source_registry 已有來源檔案 ID，但不少資料 source_locator 仍為 null 或 whole_document。
- 影響：可以追溯到專案索引，仍無法快速定位小說章節以確認細節。
- 修正：逐條補 source_locator（書名／章節／官方資料定位）及 verification_status；禁止猜測頁碼或章節。

## CI／自動化檢查
- scripts/validate_data.py：PASS，掃描 25 個 JSON 檔。
- scripts/check_agent_progress.py：PASS，9 個 Agent 登錄及進度列齊全。
- 新版 unittest：23 tests PASS。
- 原始物件互動 unittest：29 tests PASS。
- Actions Artifact：agent-progress-80 已上傳。

## 開局裁決
BLOCKED。無 P0 不代表資料庫完整。RT-A09-01 至 RT-A09-04 的 P1 仍須完成或經玩家明確接受風險；且至少要完成一次端到端模擬 dry-run 與存檔恢復，才能重新評估開局。
## 後續補強複查（2026-11-28）
- 新增 scripts/world_clock.py，支援 IANA 時區及夏令時間切換的實際經過時間計算。
- 新增 6 項時鐘測試；最新 GitHub Actions Agent Review Progress #92 PASS、Validate simulation data #51 PASS。
- 最新測試數：新版 29 tests PASS，原始物件互動 29 tests PASS，共 58 tests；25 JSON 檔驗證通過。
- 這項補強降低了時鐘計算風險，但不改變 RT-A09-04：尚未具備完整移動路徑、NPC 決策、課表排程與世界事件模擬，因此開局仍 BLOCKED。

## 第二輪資料庫擴充（2026-11-28）
- 新增 database/hogwarts_reference.json，結構化四學院、幽靈、肖像、校規、學生職務、魁地奇及學年節點。
- 新增三項測試及來源／四學院／幽靈一致性驗證。
- 最新 Actions Agent Review Progress #102 與 Validate simulation data #56 均 PASS；32 個新版測試、29 個原始物件測試及 26 個 JSON 檔驗證通過。
- 尚未解除 RT-A09-02：資料庫仍沒有足以計算路線的城堡連接圖。

## 最新 CI 複查（2026-11-28）
- Agent Review Progress #108 PASS；Validate simulation data #60 PASS。
- 新版 32 tests PASS；原始物件互動 29 tests PASS；共 61 tests，26 個 JSON 檔驗證通過。
- 開局裁決仍 BLOCKED：完整 NPC 活躍狀態、城堡路線圖、魔法百科來源定位及端到端主持 dry-run 尚未完成。


## 第三輪：來源可追溯性工具補強（2026-11-28）
- 新增 scripts/build_source_index.py，讀取 source_registry，逐條掃描咒語與魔藥各自宣告的來源檔，輸出 `build/catalogue-source-index.json`，包含匹配行號、原文片段、來源路徑及未匹配狀態。
- Agent Review Progress workflow 已加入來源索引建置步驟，並把索引與進度快照一併上傳。
- 這能讓條目回到 repo 內原始整理文件，改善 P2 的「專案來源定位」；但不等於原著章節／頁碼定位，也不代表條目已獲得獨立正典驗證。
- 本次尚待 GitHub Actions 實際執行後確認匹配率；未匹配條目會留在 unresolved，不會以猜測填補。
- RT-A09-01、RT-A09-02、RT-A09-03、RT-A09-04 仍未解除，開局狀態維持 BLOCKED。

## 第四輪：端到端機制 smoke test（2026-11-28）
- 新增 `scripts/simulation_dry_run.py` 與 `tests/test_simulation_dry_run.py`。流程從空白 SIM 模板建立隔離存檔，推進世界時間、建立 action/event、記錄 NPC 透過事件取得的觀察知識、檢查 inventory holder invariant，最後做 JSON save/restore round-trip。
- 測試地點與角色均為 synthetic fixture，不能據此宣稱城堡路線、NPC 真實行程或正典劇情已可模擬；也不讀寫 `saves/current-game.json` 或任何玩家存檔。
- GitHub Actions 已加入 smoke test。待 CI 通過後，只能將「時間／事件／NPC 知識來源／物品欄位／JSON 恢復的最小整合路徑」列為已測，不代表完整世界模擬引擎完成。
- RT-A09-04 由「完全沒有端到端樣本」縮小為「有一條機制 smoke test，但仍缺真實年份／地點／NPC／物件情境的完整主持演練」。其餘 P1 仍未解除，開局仍 BLOCKED。

### 第四輪驗收結果與紅隊修正（GitHub Actions #122，2026-11-28）
- Agent Review Progress #122：PASS；26 JSON files validated；新版 33 tests PASS；原始物件互動 29 tests PASS。
- catalogue source index：83/83 matched。首次 82/83 時，紅隊檢查索引 artifact 找到唯一缺漏為 `Animagus` 對應原始中文名稱「阿尼馬格斯」；已在條目加 `source_aliases`，索引器支援別名後重跑全數命中。
- isolated mechanics dry-run：PASS，確認 10 分鐘行動、事件建立、NPC 知識來源、物品持有者、時間線及 JSON round-trip 的最小流程。
- 重要界線：83/83 只表示找到 repo 內原始整理文件的行號，不是原著章節／頁碼；dry-run 只測機制整合，不是完整世界模擬。
- 開局裁決仍 BLOCKED：NPC 活躍狀態、可計算的地點移動、完整魔法／魔藥條目、真實情境的完整主持與存檔恢復演練仍未完成。


## 第五輪：地點分組證據檢查（2026-11-28）
- 將地點原始文件章節轉為 spatial_groups：城堡公共空間、學院交誼廳、教學專用空間、校園周邊、校外聚落及未分類恢復名稱。
- 紅隊要求分組不得被誤讀成可通行地圖，因此明確禁止從分類推導 parent/adjacency/path/floor/distance/travel time/access；未知仍維持 null／空陣列。
- 對話恢復的六個名稱增加原始索引交叉 source_id；validator 檢查 group id 與 evidence source id 必須附著於同一地點紀錄。
- 最新 CI 尚待執行；不因新增分類就解除 RT-A09-02。

- 第五輪地點分組變更已由 Agent Review Progress #141 PASS；26 JSON 檔驗證、來源索引建置、isolated dry-run、33 tests 與 29 項原始物件回歸全部通過。此結果只驗證分組與欄位一致性，不解除路線圖 P1。


## 第六輪：人物資料庫擴充紅隊審查（2026-11-28）
- 新增 40 筆 1991-1992 人物參考檔（17 staff／23 students），但明確不將部分 roster 冒充完整全校名冊。
- 新增逐名來源行索引；別名匹配問題（Fred／George 在原始文件以「弗雷與喬治」合併列出）已修正為共用原始行 locator。CI 應檢查 40/40，未命中不得以人名猜測補定位。
- 新增 32 筆核心人物 claim-level fact records；13 筆官方補充來源分層為 official_supplement。人物事實加上時間範圍與主持限制，避免全系列回顧資訊提前洩漏；12 位核心 NPC 的補充行為證據也綁定來源。
- 新增 13 條公開關係／職務邊與 2 個群組。此圖不含信任、好感、敵意等動態關係分數，避免將隊職或院長職務誤作私人情感。
- **仍保留 P1 RT-A09-01：** 參考檔不等於 active NPC state。尚無逐人完整的目標、日程、當前所在地、私人知識與記憶；不能據此宣稱 NPC 已可自主生活。
- 最新 CI 對本輪來源索引及新測試的驗收尚待完成；不預先宣稱 PASS。

### 第六輪 CI 驗收（Agent Review Progress #185，2026-11-28）
- 29 JSON files validated；NPC roster source index 40/40 matched、0 unresolved。
- 新版 37 tests PASS；原始物件互動 29 tests PASS；progress registry 與 dry-run PASS。
- 新增的 22 筆人物事實與 9 條公開關係邊均通過來源 ID／NPC 端點驗證。
- 紅隊結論：reference data layer 結構與追溯性通過；RT-A09-01 仍是 P1，因為這些仍不是可直接執行的 active NPC state，不能讓主持器假裝知道每個人的私人目標、秘密、日程和位置。

### 第六輪擴充 CI（Agent Review Progress #201，2026-11-28）
- 29 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 38 tests PASS；原始物件互動 29 tests PASS。
- 32 筆 claim-level NPC facts、13 條公開關係／職務邊及 12 位核心人物的補充證據來源檢查通過。
- 紅隊仍不核准開局：reference profiles 是主持參考資料，並未解決 active NPC state、真實日程、秘密知情者及離屏自主決策。


## 第七輪：課程資料庫擴充（2026-11-28）
- 新增 1991-1992 科目目錄，將原始專案 13 份 subject files 結構化為課程範圍、教師、年級門檻、代表性單元、技能、評量及安全限制。
- 8 門一年級基礎／必修與 5 門三年級起選修分開；1991-1992 奇獸飼育學教師保持 null，避免將海格 1993 年起的職務提前。
- 13 個科目來源逐筆登錄，curriculum/world references 已掛接；測試要求 weekly_slots、lesson_order 仍為 null，禁止將未知週課表冒充正典。
- **仍保留 P1：** 目前只建立科目參考，不是每週 timetable；沒有時段仍不能做正式課表衝突、缺課或 NPC 到課模擬。地點移動圖也未解決。

### 第七輪課程資料庫 CI 驗收（Agent Review Progress #219，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 40 tests PASS；原始物件互動 29 tests PASS。
- 13 科目來源、教師端點、年級門檻與不虛構 timetable 的限制均通過測試。
- 紅隊仍維持 BLOCKED：課程參考資料不能代替每週鐘點表；位置圖未完成前也不能推導上課移動耗時。

- 課程目錄另補 8 門科目的教師教學特徵摘要，全部綁定 1991-1992 教職員索引來源，並標記為部分摘要；紅隊確認不得將其當作完整人格或固定課堂表演。新增來源限制測試。

### 教師教學特徵驗收（Agent Review Progress #236，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 41 tests PASS；原始物件互動 29 tests PASS。
- 課程教師摘要皆有來源及範圍限制；不會將部分人物印象轉成完整人格或固定課堂行為。
- 開局仍 BLOCKED：每週課表與可計算地點圖仍未完成。

## 第八輪：NPC 家族與行為／知識邊界紅隊檢查（2026-11-28）
- 新增家族網涵蓋 Weasley、Potter／Dursley、Malfoy、Longbottom；每條關係邊附來源 ID 與時間範圍，offstage relatives 不會自動成為 active NPC。
- 風險控制：不將親屬關係推導成親密／信任，不將後世子女與婚姻提前，不把推測性 Weasley 祖系納入已確認圖。
- 行為參考僅納入 9 位 roster NPC 的官方補充摘要；未被來源支持的私人目標、恐懼、日程與衝突反應保留 unknown。
- 知識政策要求每筆 NPC knowledge 有取得管道、事件／人物／文件來源、取得時間、信心及揭露範圍；本輪未指定任何秘密持有人，避免錯誤洩漏劇情。
- 新增測試覆蓋來源登錄、圖端點、roster 狀態、行為證據 provenance 與 knowledge template；待 CI 實際驗收。
- 紅隊仍保留 P1：沒有 active NPC state、真實行程與自主決策引擎；此輪不能視為已解決 NPC autonomy。

## 第九輪：NPC 知識驗證器紅隊複查（Agent Review Progress #275，2026-11-28）
- 驗證器已檢查知識來源、取得管道、knowledge_type、推論依據、秘密揭露條件與 confidence 範圍；dry-run fixture 已與新契約一致。
- 測試曾先後抓到 fixture 缺少 acquisition_channel，以及秘密測試意外提供 source_event_id 而不再是 source-free case；均已依測試目的修正。
- Agent Review Progress #275 PASS：33 JSON files；新版 50 tests；原始物件互動 29 tests；NPC 40/40、catalogue 83/83 source locators；mechanics dry-run PASS。
- **紅隊判定：知識欄位驗證風險降低，但 RT-A09-01 尚未解除。** active NPC states、秘密持有人名單、角色實際日程、離屏決策及長時間世界推進仍未實作。

## 第十輪：第一學年事件時間線紅隊檢查（2026-11-28）
- 時間線以第一集 17 章為定位依據，新增 14 個事件節點；章節順序與日期精度分開保存。
- 只有 7/31、9/1、10/31、12/25 使用已知日期；其他事件不猜測具體日期，order 只表示敘事順序。
- 場景名稱新增至 location index，但 spatial group 只表示來源分類，connections、level、travel time 仍未知。
- 參與者不等於所有目擊者；事件資料不自動生成 NPC knowledge。知情者需透過事件目擊與傳播機制另行建立。
- 新增 4 項時間線測試；等待 CI 驗收。
- RT-A09-02 仍未解除：地點名稱與場景識別不等於可計算的移動圖。

### 第一學年時間線複驗（Agent Review Progress #297，2026-11-28）
- 事件測試曾發現 EVT-1991-008 的 `gryffindor_common_room` 不在 location index；已改用現有 `gryffindor_tower`，並補登 `hogwarts_express`。
- 14 個事件的 participant、location、source references 與日期精度均通過；不自動建立 NPC knowledge。
- CI #297 PASS：34 JSON；54 新版 tests；29 原始物件回歸；NPC 40/40、catalogue 83/83 source-line indexes。
- 紅隊維持 RT-A09-02 P1：地點名稱索引仍不是可計算地圖；時間線也不是完整逐日校曆。

### 事件參與者紅隊校正（2026-11-28）
- 自查原著章節後發現兩筆過度列入參與者：Quirrell 不應列為萬聖節女生盥洗室巨怪事件的現場參與者；Dumbledore 不在活板門地下最後對峙現場。
- 已移除上述錯誤參與者，將最終事件描述拆清楚為地下關卡／最後對峙，另新增 Harry 在醫療翼醒來後與 Dumbledore 談話的後續事件。
- 這項修正避免把「劇情相關人物」等同「現場參與者」，也將後續揭露限制在實際談話場景。

### 15 節點時間線獨立複驗（Agent Review Progress #309，2026-11-28）
- 對照第一集章節順序修正兩項參與者錯置：Quirrell 不在女生盥洗室巨怪事件現場；Dumbledore 不在活板門地下最後對峙現場。
- 新增 Harry 醒來後於醫療翼與 Dumbledore 談話的後續節點，避免把後續揭露提前同步。
- Agent Review Progress #309 PASS：34 JSON、54 tests、29 原始物件回歸；NPC 40/40、catalogue 83/83；dry-run PASS。
- **紅隊仍維持 BLOCKED。** 地點路線圖、active NPC 狀態、真實日程、NPC 秘密持有人及完整自主決策仍未完成。

## 第十一輪：NPC 狀態種子與知識矩陣紅隊檢查（2026-11-28）
- 40 位 roster 人物均有狀態種子；所有狀態明確為 reference_seed_not_live，沒有把未指定的 SIM 開局時間、角色位置、活動或身心狀態偽造成已知。
- 知識矩陣只授權 self-only 身分／職務／學院／年級；跨 NPC grants=0、plot-secret grants=0。這不是秘密知情者矩陣，秘密持有人仍未建立。
- 日常節奏只有 breakfast / lessons / lunch / evening 等通用階段；start/end 全為 null，不能用它判斷角色在某時刻的實際位置。
- 新增測試檢查 roster 完整性、provenance、知識隔離、空白狀態與 runtime validator；待 CI 驗收。
- **紅隊仍維持 BLOCKED。** 缺少實際 SIM 起始條件、個別秘密持有人、可計算日程、事件驅動知識更新與離屏行動排程器。

### 第十一輪 CI 驗收（Agent Review Progress #331，2026-11-28）
- 第一次 CI 因 staff routine 階段數測試門檻不適用而失敗；將測試改為依 profile 分別要求學生 7 階段、教職員 3 階段後重跑。
- #331 PASS：37 JSON、60 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83 source-line index；mechanics dry-run PASS。
- 狀態種子覆蓋 40 人，但全數仍是 reference_seed_not_live；知識矩陣只給 self-only，不會誤把角色變成全知。
- **紅隊仍維持 BLOCKED。** 尚未有 event-driven knowledge propagation、實際秘密持有人、NPC action scheduler、個人課表及完整位置圖。

## 第十二輪：NPC 知識傳播引擎紅隊驗收（Agent Review Progress #340）
- 8 項測試通過：未列入 perception 的參與者不會得到事件細節；報告者必須先持有資訊；接收者得到 hearsay 而非 confirmed；秘密未經逐次授權不能轉述；轉述不會自動傳給第三人。
- #340 PASS：37 JSON、69 tests、29 原始物件互動回歸；NPC source index 40/40、catalogue 83/83；mechanics dry-run PASS。
- 紅隊注意：引擎刻意不自行推算視線、聲音或注意力；若上游錯誤提供 perception list，仍可能錯誤賦予知識。必須補場景 perception resolver 並由位置圖／遮蔽物支持。
- **BLOCKED 保持不變。** 沒有個別秘密持有人與日常自主排程，仍不能正式開局。

## 第十三輪：NPC 日程解析器紅隊驗收（Agent Review Progress #347）
- 空日程及 unverified schedule 明確回傳 unknown，避免把資料缺失解讀成角色有空。
- once/daily/weekly 與例外日期測試通過；同優先級衝突不任意裁決；未提供地點不推測 location。
- #347 PASS：37 JSON、77 tests、29 原始物件互動回歸；NPC source index 40/40、catalogue 83/83；dry-run PASS。
- 尚未解決：個別 NPC 的真實日程、跨午夜活動、位置圖與移動時間整合、日程驅動的離屏行動。
- **BLOCKED 保持不變。**


## 第十四輪：場景感知解析器獨立紅隊檢查（2026-11-28）
- 新增的感知解析器採 fail-closed：視覺與聽覺均須明確的注意力、時間重疊與媒介條件；未知值不會被視為 true。
- 正向觀察只分配給 evidence 中明確列出的 NPC；participants 與 location_id 不會自動傳播感知。
- 紅隊限制：解析器本身不計算座標、視線、聲學、距離或遮蔽物，只驗證上游提供的 evidence。若上游造假或錯誤標記 clear/audible，這一層無法識別。
- 目前無可計算地圖與真實 NPC 位置，因此沒有任何正典角色被自動賦予感知。此項不能解除 RT-A09-01、RT-A09-02 或 RT-A09-04。
- Agent Review Progress #367 PASS：37 JSON、91 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；dry-run PASS。Validate simulation data #175 PASS。
- 整合測試確認感知輸出能正確寫入 knowledge，未知視線與被遮蔽的觀察不會寫入。這只證明 evidence gate 的邏輯，不驗證上游證據是否符合真實城堡空間。
- **開局維持 BLOCKED。** RT-A09-01（active NPC state）、RT-A09-02（可計算地圖）、RT-A09-03（百科完整度）、RT-A09-04（完整端到端模擬）均未解除。


## 第十五輪：NPC 行動規劃器獨立紅隊檢查（2026-11-28）
- planner 只挑選呼叫端提供的候選，不自行產生目標；目標必須逐字存在 NPC 已記錄的短期／長期目標。
- schedule 必須已解析且涵蓋當前時間；候選 schedule_id 必須相符。location 有值時要求 NPC current_state.location_id 明確相同。
- 每個 satisfied 前置條件都必須有 evidence reference；行動來源狀態需可信；required_knowledge 必須通過 NPC 個體知識閘門。
- 同優先級平手回傳 conflict；純規劃，不執行或改寫狀態。
- 紅隊限制：candidate action 仍是上游輸入；此模組不會自主產生候選，也不會計算 NPC 是否能在時間內移動。空白日程、目標與位置仍會使 NPC 無法行動。
- Agent Review Progress #391 PASS：37 JSON、107 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；dry-run PASS。Validate simulation data #186 PASS。
- 16 項 planner tests 通過；未授權的目標／來源／前置條件不能驅動行動，planner 為 read-only，並以衝突狀態處理平手。
- **開局維持 BLOCKED。** RT-A09-01、RT-A09-02、RT-A09-04 仍未解除；目前仍無可供真實 NPC 使用的完整目標、個人日程與位置狀態。


## 第十六輪：地點導航引擎獨立紅隊檢查（2026-11-28）
- 新增有向加權路線解析，路徑時間僅來自明確 edge duration；不推定反向通行。
- 每條可用 edge 均需 provenance ID；canon-confirmed／verified 還應由可追溯原著／官方來源支持。simulation_rule 明確不是 canon map evidence。
- 任何未驗證邊、無來源邊、門禁未確認、封閉通道、移動樓梯未對齊均不可使用。
- 真實資料盤點結果：38 個地點、7 個 spatial groups、0 條 connections。當前地圖沒有可計算路線，故 route engine 只能通過合成圖測試。
- Agent Review Progress #443 PASS；Validate simulation data #210 PASS。38 JSON、125 tests、29 原始物件互動回歸通過；9 location evidence records 驗證；NPC 40/40、catalogue 83/83；dry-run PASS。
- **開局維持 BLOCKED。** RT-A09-02（可計算且有證據的地圖）未解除；38 個節點仍 0 條可用路線邊，RT-A09-04 端到端移動仍未解除。


## 第十七輪：位置證據庫獨立紅隊檢查（2026-11-28）
- 位置證據採 claim-level provenance；外部 Lexicon 條目均標為 secondary_reference，不可單獨宣告 canon 或授權 route edge。
- 9 條空間線索均 route_usable=false，保留多學年時間範圍與不確定語氣；沒有把 fan floor plan 當成官方地圖。
- 新增驗證器檢查來源、地點、時間範圍及 secondary-to-canon 升格漏洞。
- **開局維持 BLOCKED。** 目前 38 個地點、0 條路線邊；RT-A09-02 未解除。


## 第十八輪：原著章節 locator audit 獨立複查（2026-11-28）
- 逐條為 9 筆位置證據建立候選章節定位：PS7、PS8、GOF17、GOF21、CS13、OP32；另引用 Rowling 官方 Hufflepuff common-room 補充資料。
- 紅隊修正範圍：PS8 的 142 階梯段落不能證明入口大廳至魔藥學教室的特定門與路徑；GOF17 的後方小前室不應自動等同 PS7 的新生等候室；史萊哲林交誼廳連通沒有找到原著定位；醫療翼 1992–93／1995–96 線索不可回填 1991–92。
- 章節定位目前是「候選 locator」，不是已獨立逐字核對原著文本。所有 audit row 強制 primary_text_checked=false、route_authorized=false；二手索引找到章節不會自動變成 verified canon 或路線邊。
- 新增 locator audit validator 與 6 項測試，檢查九筆覆蓋、來源型別、時間適用性、無定位項及路線授權閘門。Agent Review Progress #468 PASS、Validate simulation data #226 PASS；39 JSON、131 tests、29 原始物件回歸通過；locator audit 9/9 通過。
- **紅隊裁決：RT-A09-02 仍為 P1，開局維持 BLOCKED。** 章節定位稽核改善來源追溯，但 38 個節點仍為 0 條路線邊；完整逐字核對與可計算地圖尚未完成。

 
## 第十九輪：原著逐段核對與空間關係層紅隊審查（2026-11-28）
- 原著直接檢視 PS7、PS8、GF17、GF21、CS12；9 條位置線索中 7 條具直接文本檢視紀錄，醫療翼位置仍保留 CS／OP 跨年份推論，非原著地圖重建仍只是方法論警示。
- 找出並修正高風險錯誤：PS8 的「Potions lessons took place down in one of the dungeons」不代表 Entrance Hall 有一條直達 Potions classroom 的特定門。原 evidence 已移除這個虛構通路。
- Slytherin common room 現有 CS12 原著定位：地下房間、藏在石牆後；不代表它直接連到 Entrance Hall，也不代表 1991–1992 route。
- 新增四個原著描述空間節點與 8 條 temporal-scoped spatial relations。所有 relation 明確 route_authorized=false、travel_time_minutes=null、coordinates=null，且不寫入 locations[].connections。
- 新增 validator 與測試，確保端點、來源型別、學年、未知耗時／座標與路線授權閘門。CI #520／#252 PASS：40 JSON、139 tests、29 原始物件回歸；定位 9/9、空間關係 8/8；42 nodes、0 navigation edges。
- **紅隊裁決：RT-A09-02 仍 P1，開局 BLOCKED。** 這輪改善空間資料可信度與粒度，但沒有製造可計算路線，也沒有 active NPC position、日程或完整感知幾何。

 
## 第二十輪：學年空間證據解析器紅隊檢查（2026-11-28）
- 新增 resolver 依 school_year 過濾 8 條空間證據；later-year evidence 不會進入 earlier-year simulation。
- Undated Rowling supplement 以 undated_source_not_year_confirmed 保留，不能升格成 1991–1992 已驗證現況。
- Resolver 純讀取，不建立 navigation edges、movement events、travel duration、coordinates 或 access grants；導航仍由獨立 route engine 管理。
- 新增 6 項測試，涵蓋 1991–1992／1992–1993／1994–1995 範圍、方向性與零副作用；isolated mechanics dry-run 也已整合年份隔離斷言。
- CI #543／#265 PASS：40 JSON、145 tests、29 原始物件回歸；定位 9/9、空間關係 8/8；dry-run 與 1991–1992 空間 evidence scope PASS。
- **RT-A09-02 仍 P1，開局 BLOCKED。** 空間 evidence 已可按年份查詢，但仍沒有 1991–1992 可計算路線、時間估算或 active NPC position。

 
## 第二十一輪：日期限定路線與導航時間紅隊檢查（2026-11-28）
- PS7 的新生入校場景直接支持 Entrance Hall → 新生等候室 → Great Hall 的有向順序；新增兩條 route edge，僅 valid_dates=["1991-09-01"]。
- 每段 1 分鐘屬 simulation_rule estimate，不是 canon duration；edge 必須附 duration_source_status 與 duration_note。沒有反向 edge，不推定雙向通行。
- 未提供日期或指定其他日期時，兩條邊均不可用；指定 1991-09-01 時才可得到 2 分鐘的局部路徑。dry-run 與 CI CLI 都已測試。
- CI #576／#282 PASS：40 JSON、150 tests、29 原始物件回歸；42 nodes、2 date-scoped edges；一般圖 0 usable，1991-09-01 圖 2 usable；dry-run route PASS。
- **RT-A09-02 仍 P1，開局 BLOCKED。** 目前只覆蓋一個入校場景，沒有整個城堡的可持續路線、通行權、樓梯狀態與時間資料。

 
## 第二十二輪：導航邊證據對齊紅隊檢查（2026-11-28）
- 新增 route validator，確保每條 connection 的起終點與 spatial relation 完全一致，日期／學年範圍不得超出原著證據，undated supplement 不得授權 route。
- 模擬估時需附 simulator rule source 與 note；日期限定邊必須有 exact valid_dates 與 valid_school_years。
- CI #592／#291 PASS：40 JSON、157 tests、29 原始物件回歸；spatial relation 8/8、route evidence 2/2；dry-run PASS。
- **紅隊裁決：RT-A09-02 仍 P1，開局 BLOCKED。** 目前只存在 PS7 1991-09-01 入校場景的兩段局部路線，完整城堡路線、門禁、動態樓梯與 NPC 位置尚未完成。

 
## 第二十三輪：葛來分多肖像密碼入口紅隊檢查（2026-11-28）
- PS7 直接描述新生跟隨 Percy 從 Great Hall 經多段樓梯／走廊抵達胖女士肖像；Percy 提供密碼，肖像打開後進入葛來分多交誼廳。
- 新增 portrait entrance node、兩條 spatial relations 與兩條日期限定 route edges。密碼門 edge 必須有 access_granted 與 access_note，並且對應 spatial relation 明確標記 access_controlled=password。
- 10 分鐘／1 分鐘均為 simulation_rule estimates；不得說成原著明示耗時。密碼只在該場景被 Percy 提供，其他角色／日期必須重新確認。
- CI #623／#307 PASS：40 JSON、162 tests、29 原始物件回歸；spatial relations 10/10、navigation routes 4/4；43 nodes、4 edges；指定 1991-09-01 有 4 usable edges，其他日期不啟用。
- **RT-A09-02 仍 P1，開局 BLOCKED。** 目前仍只覆蓋 1991-09-01 的局部新生路線；其餘城堡、移動樓梯、通行權、NPC 位置與可持續時間表尚未建成。

 
## 第二十四輪：PS7 黑湖至葛來分多塔路線紅隊檢查（2026-11-28）
- PS7 Chapter 7 直接描述：黑湖岸邊登船、橫越湖面、穿過懸崖藤蔓開口與隧道抵達地下港口、攀爬岩道至城堡陰影草地、石階、橡木正門、入口大廳；排序與晚宴後另有大廳至葛來分多塔路徑。
- 新增 5 個位置節點、LOC-EV-010、5 條 spatial relations 與 5 條 date-scoped route edges；既有 4 條邊合計 9 條。全部限定 1991-09-01。
- 23 分鐘全程為模擬估時，非原著時間；原著不提供精確座標或隱藏走廊的中間幾何。此 aggregate route 不可被描述成完整平面圖。
- CI #664／#326 PASS：40 JSON、164 tests、29 原始物件回歸；evidence 10/10、locator 10/10（9/10 direct text inspected）、spatial 15/15、route edges 9/9；dry-run 完整入校路線 PASS。
- **RT-A09-02 仍 P1，開局 BLOCKED。** 路線只對 1991-09-01 入校場景有效；其他日期、其他學年與城堡其餘區域尚無完整路線。

 
## 第二十五輪：開場場景與知識傳播紅隊檢查（2026-11-28）
- 新增 PS7 八事件時間線；NPC 只按原著明確點名，未列出者不推測。場景序號不是精確時鐘，沒有創造任何 live state 或 persistent position。
- 知識事件分清 Harry 的直接觀察與 Percy 對 Harry 的一對一報告。Harry 不會從目光／傷疤反應直接知道教師姓名；Percy 的 Snape 身分報告在 Harry 端是 hearsay，需歸因。
- Knowledge bridge 先驗證 Percy 有來源化 prior knowledge，再呼叫 NPC knowledge engine；不向 Ron 或其他新生擴散，不建立持久記憶。
- CI #694／#343 PASS：40 JSON、178 tests、29 原始物件回歸；8 scene events、9 route edges、15 spatial relations；dry-run scene knowledge bridge PASS。
- **RT-A09-02 仍 P1，開局 BLOCKED。** 這是單一開場場景的事件／知識樣本，不代表所有 NPC 已有目標、私人知識、日程、長期記憶與自主生活。

 
## 第二十九輪：空間證據分層與 CI 回歸檢查（2026-11-28）
- LOC-EV-003 僅支持 Potions 在某個 dungeon 上課，不支持 Entrance Hall → Potions classroom 路線；LOC-EV-004 的 PS4 後期場景與作者補充分開保存，未授權 1991–1992 通行；LOC-EV-006 不與 PS7 新生等候室合併。
- CoS12 只支持 Slytherin common room 位於地下空間，適用 1992–1993；無入口大廳直連證據。
- 8 條 spatial relations 全部 route_authorized=false；沒有增加導航邊。
- 直接文本檢視宣告現在必須附 inspection URL、locator、inspection basis 與 limitations，避免只靠狀態字串宣稱已核對。
- CI #747 發現魔藥 locator 測試期望至少 6 筆，但實際資料只有兩筆已直接定位。修正測試使其鎖定兩筆已核對條目，不虛構另外四筆。魔藥目錄其餘 19 筆仍是未定位／部分核實。
- **CI #753／#373 PASS：** 41 JSON、184 tests、29 原始物件回歸；位置證據 10/10、locator 10/10（9/10 直接文本檢視）、spatial relations 15/15、route evidence 9/9；完整 PS7 入校路線 dry-run PASS。\n- A05 仍未通過：魔藥 21 筆僅 2 筆有原著定位，62 筆咒語僅 6 筆有定位；A09 仍未通過：沒有 live active NPC 狀態與全年可用的完整城堡路線。


## 第三十輪後續獨立紅隊複查（2026-12-03）

### 新增能力：1991-09-01 開場場景主持資料包
- 檢查 `scripts/build_host_scene_context.py`、`engine/HOST_SCENE_CONTEXT.md`、`tests/test_host_scene_context.py` 及 Agent Review Progress workflow。
- 資料包逐事件使用原著場景時間線與 NPC 參考人物檔；每位 NPC 的場景位置綁定單一 event_id，不轉成持續性 current location。
- 知識快照只處理截至當前事件的資料；Percy → Harry 報告仍為一對一 hearsay，沒有向 Ron 或全體新生擴散。
- 未知時間、耗時、私人目標、個人課表與秘密持有人保持 unknown；不把未逐名列出的群體擴寫為人物。
- 9 項新回歸測試、完整 194 項新版測試、29 項原始物件回歸，以及 CI 中的 host-context compiler step 均通過；Agent Review Progress #762 PASS、Validate simulation data #377 PASS。

### 獨立判定
- **此功能範圍：PASS。** 1991-09-01 八事件的來源化場景資料包可供主持查詢，且沒有建立持續性玩家／NPC／世界存檔。
- **完整長期模擬：仍 BLOCKED。** 本輪沒有解除 RT-A09-01（完整 live NPC state／個人目標／秘密知情者／長期日程／離屏自主行動）、RT-A09-02（全年可用地點路線）、RT-A09-03（完整咒語與魔藥百科）、RT-A09-04（真實情境長時間主持與存檔恢復）。
- 不因開場場景資料包通過而宣稱整個霍格華茲模擬器已可不受限制地主持。


## 第三十一輪後續獨立紅隊複查：官方魔法補充來源（2026-12-03）
- 檢查 `database/source_registry.json`、`database/spell_catalogue.json` 與 `tests/test_magic_catalogue.py`。
- 8 筆官方補充來源均登錄為 `official_supplement`，每條證據都明確標示不等於原著章節定位，也不會自動授予角色學習狀態或熟練度。
- 原著直接檢視定位數量未被提升或偽造；既有 6/62 咒語與 2/21 魔藥章節定位維持不變。
- Agent Review Progress #772 PASS、Validate simulation data #381 PASS；41 JSON、194 新版 tests、29 原始物件回歸、catalogue source index 83/83 matched。
- **判定：PASS WITH NOTES。** 官方補充來源交叉驗證完成；逐條原著定位及完整魔法百科仍未完成，A05 不解除。


## 第三十二、三十三輪後續獨立紅隊複查：NPC 來源與有界自主（2026-12-03）
- 30/40 NPC 參考人物已連結官方人物補充來源，並同步至 1991-1992 roster；未取得官方資料的角色沒有被推測補完。
- 公開關係網 17 條，新增的友誼邊使用官方來源並保留 undated_series_reference；沒有轉成動態信任、好感或戀愛狀態。
- 有界自主政策將 inference 限定為當前可觀察場景中的 ephemeral 反應；不建立私人秘密、長期私人目標、知識傳播或不可逆事件。未知位置／日程／門禁維持 fail-closed。
- simulation_rule 必須在個別 SIM 明確啟用；玩家介入可使原著基準時間線分支。
- CI Agent Review Progress #809 PASS、Validate simulation data #393 PASS：42 JSON、204 新版 tests、29 原始物件回歸；policy validator、host-context compiler、source indexes 與 mechanics dry-run 均 PASS。
- **判定：PASS WITH NOTES。** 當前場景內 NPC 短期反應規則可供主持使用；完整 live NPC state、全年日程、離屏位置／行動與存檔恢復仍未完成，完整長期模擬繼續 BLOCKED。


## 第三十四輪後續獨立紅隊複查：SIM runtime 初始化與時鐘（2026-12-03）
- 檢查 `scripts/simulation_runtime.py`、`engine/SIM_RUNTIME.md`、`saves/SIM-TEMPLATE.json` 與 `tests/test_simulation_runtime.py`。
- 初始化必須有 SIM ID、玩家名稱及玩家自訂的精確起始時間；時鐘限於 1991-09-01 至 1992-08-31，並明確標示精確時間不是原著正典時間。
- 40 筆參考 NPC 現可實例化為 SIM-local records；所有未有證據的地點、活動、個人日程、目標、記憶及動態關係維持 unknown／空集合。
- 時鐘推進只套用明確可信課表；未知課表不視為自由時間；課表地點與目前位置不一致時阻擋，不瞬移。
- 初始化與時鐘推進寫入非劇情系統事件；JSON round-trip 後仍可繼續推進；exclusive-create 防止覆寫既有存檔。
- CI Agent Review Progress #822 PASS：42 JSON、216 新版 tests、12 runtime 專項 tests、29 原始物件回歸均通過。
- **判定：SIM runtime 基礎層 PASS WITH NOTES。** 40 筆 NPC active records 與世界時鐘已可初始化／推進；但這不等於 NPC 具備完整生活。個人課表、可信位置／路線、目標生成規則、行動執行器、長期記憶與跨日恢復壓力測試仍未完成。
- **A09 RT-A09-01 仍 P1。** 本輪只解除「SIM 內沒有 NPC active records」這個基礎缺口；完整目標、秘密知情者、個人日程及離屏自主生活仍未達標。


## 第三十五輪補充：模擬規則啟用狀態審查（2026-12-03）
- 發現 scheduler 對 `simulation_rule` 的信任檢查不完整：原本只確認來源類型，未要求 `rule_id`，也未查詢該規則是否在當前 SIM 啟用。
- 風險：未啟用的模擬規則只要出現在 NPC schedule 即可執行，造成規則設定與世界狀態越權。
- 修正：每筆模擬規則必須有 `rule_id`，且該 ID 必須列於當前存檔 `simulation_context.active_simulation_rules`；runtime 以該存檔的啟用集合解析。未啟用／缺 ID 均 fail-closed 為 unknown。
- 新增 scheduler 與 runtime 整合測試；CI 尚待本輪提交後實際結果。
- 判定：此單一缺陷修正後可進入 CI 驗證，但不解除 RT-A09-01（NPC 個人日程／離屏自主）、RT-A09-02（可計算路線）及端到端開局 BLOCKED。
