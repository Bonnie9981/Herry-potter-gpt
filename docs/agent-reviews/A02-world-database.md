# A02 首輪審查：世界資料庫

- 日期：2026-11-28
- 檢查基準：development/agent-review-system，流程建立後 HEAD 4cc80e2857dd927639e0db9a1e66e5bae3ef6dfc
- 結論：FAIL（世界資料不足以支援連續空間與校園日常模擬）

## 檢查範圍
database/world.json、database/locations.json、original/global/hogwarts/curriculum.md、original/global/hogwarts/canon-school-timeline.md、original/docs/霍格華茲資料庫完整度稽核.md。

## 已確認
1. world.json 的 calendar/time 全為 null，classes/items/events 為空陣列。
2. locations.json 只有 8 個已確認名稱，source_status 為 conversation-summary，並非原始 GPT 匯出逐字稿。
3. locations.json 沒有樓層、座標、相鄰關係、路線、距離、門禁、開放時間、常駐角色或逐地點來源欄位。
4. curriculum.md 有七門一年級必修、飛行課與三年級起選修的摘要，但沒有可直接排課的每週課表。
5. 資料庫完整度稽核本身已將地點、人物、課程與互動物件列為高優先缺口，且警告只增加名稱清單不代表可用。

## 缺陷
### A02-01｜P1｜地點無法構成可計算的空間圖
- 證據：database/locations.json 僅有 location_id/name/status/interactions。
- 影響：移動耗時、路線、相鄰房間、樓梯移動、門禁及 NPC 是否能及時抵達都只能臨場猜測。
- 修正：新增 location schema，包含 parent_id、level、zone_type、connections、travel_time_estimate、access_rules、opening_hours、visibility、source_status、source_ids。未核實數值標 inference 或 unknown。

### A02-02｜P1｜世界時鐘與課程表沒有可執行資料
- 證據：world.json calendar/time 為 null；classes 為空；curriculum.md 只有科目摘要。
- 影響：無法穩定判斷上課時間、課堂衝突、缺課、作業與 NPC 日程。
- 修正：將原著可確認資料與 simulation_rule 課表分開；建立學期日曆、鐘點表模板與年級科目表，先標為推定，不冒充正典。

### A02-03｜P2｜地點來源不可追溯到原始設定
- 證據：locations.json 註明來源是對話摘要，圖書館第一事件內容未恢復。
- 影響：可能誤把摘要或推測當成原始 GPT 設定。
- 修正：保留目前八個名稱但標記來源層級；第一事件維持 not_recovered，等待原對話或附件。

## 未確認
- 原始 GPT 是否還有未匯出的城堡地圖或地點知識附件。
- 原著沒有提供的精確距離、每週課表與開放時間不得推定為 canon。

## 建議下一步
先建立可標記 unknown 的空間圖與排課資料模型，再按可信來源填入；不要先大量新增未核實地點。

## 修正追蹤（2026-11-28）
- 地點索引由 8 擴充至 29 個名稱，新增 parent/level/connections/travel time/access/source 欄位；未知值保留 null。
- 新增 1991-1992 課程參考資料，包含七門一年級必修、飛行課、三年級起選修、教授及考試年級；未捏造週課表時間。
- **仍 FAIL：** connections、樓層、門禁與移動耗時仍未有可核實資料，尚不能計算實際路線。

### 第二輪資料整理（2026-11-28）
- 新增 database/hogwarts_reference.json：四學院、代表幽靈、肖像規則、校規、級長制度、魁地奇球隊與計分、學年節點。
- 以 source_registry 連結原始專案文件，並新增四學院／幽靈、七人球隊、金探子計分及未知節慶日期測試。
- 最新 CI：32 新版測試及 29 原始物件測試全部通過。
- **仍 FAIL：** 地點路線、樓層、門禁與耗時沒有足夠來源，不可用這份參考庫假裝已完成可導航城堡地圖。


## 後續補強：來源章節式空間分組（2026-11-28）
- `database/locations.json` 新增 spatial_groups，依原始地點索引章節分為城堡公共空間、學院交誼廳、教學專用空間、校園周邊及校外聚落；對話恢復但無法分類的「交誼廳」維持 recovered_unclassified。
- 六個對話恢復名稱（圖書館、大廳、庭院、魔咒學教室、溫室、黑湖）補上原始地點索引的交叉來源 ID；分組本身有來源章節 locator。
- 明確聲明 spatial_group 只作分類，不表示父子包含、樓層、相鄰、路徑、距離、耗時或門禁；connections 與 travel_time 仍不虛構。
- `validate_data.py` 與世界資料測試已加入分組 ID 及證據關聯檢查；GitHub Actions Agent Review Progress #141 PASS；26 JSON 檔驗證、33 tests 與 29 項原始物件回歸皆通過。
- **仍 FAIL：** 可計算城堡路線圖及移動時間尚未建立。


## 第三輪：學年科目與課堂資料庫（2026-11-28）
- 新增 `database/lesson_catalogue_1991-1992.json`：將原始 academics/subjects 的 13 門科目拆成可查詢條目，包含課程範圍、教師、年級門檻、已知代表性單元、技能、評量與安全限制。
- 8 項一年級基礎／必修課程與 5 項三年級起選修分開；魔法生物飼育學 1991-1992 教師維持 null，沒有把 1993 年起任教的海格提前套用。
- 漂浮咒、火柴變針、疔瘡藥水等僅作來源已列的代表性課程，沒有捏造每週順序或日期；所有 weekly_slots、lesson_order 維持 null。
- 新增 13 筆逐科 source_registry 記錄，世界索引與 1991-1992 curriculum 均已掛接 lesson catalogue。
- 新增測試檢查來源 ID、教師 ID、年級門檻及「沒有偽造週課表」。
- **仍 FAIL：** 每週課表、每堂課日期與時段、逐週教學進度未有可核實來源；此目錄是科目參考，不是可直接排程的完整 timetable。

### 課程資料庫 CI 驗收（Agent Review Progress #219，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 40 tests PASS；原始物件互動 29 tests PASS。
- lesson catalogue 的 13 科來源 ID、任課教師 ID、年級門檻與週課表 unknown/null 邊界測試通過。
- **仍 FAIL：** 沒有經來源核實的每週鐘點表、逐堂課日期及移動圖；不能進行精確缺課／到課時間模擬。

- 另為 8 門有來源摘要的科目補上教師教學特徵證據（如 McGonagall 重視規矩、Flitwick 教學細緻、Snape 嚴厲、Hooch 重視飛行安全）；每筆連結教職員來源並註明不是完整教學風格，不將摘要寫成固定台詞或每堂課腳本。

### 教師教學特徵補強驗收（Agent Review Progress #236，2026-11-28）
- 30 JSON 檔驗證通過；NPC source index 40/40 matched、0 unresolved。
- 新版 41 tests PASS；原始物件互動 29 tests PASS。
- 教師教學特徵的來源 ID 與範圍限制測試通過；週課表仍保持未知，沒有新增虛構時段。

## 第三輪：1991–1992 第一集事件時間線（2026-11-28）
- 新增 `database/world_event_timeline_1991-1992.json`：建立 14 個按原著章節排序的事件節點，涵蓋 1991 年夏季至 1992 學年結束。
- 日期只在有依據時填入：Harry 生日 7/31、開學 9/1、萬聖節 10/31、聖誕節 12/25；其餘使用 relative_order、month_or_season 或 unknown，date 保持 null。
- 新增 8 個第一集章節可確認的場景名稱，標記為 novel_chapter_reference_only；沒有補造樓層、路線、座標或移動時間。
- 每筆事件有章節定位、參與者、來源及主持限制；timeline 不自動把事件內容寫入 NPC 知識。
- 新增事件唯一性、來源／人物／地點端點、日期精度與知識隔離測試；CI 待驗收。

### 第一學年事件時間線 CI 驗收（Agent Review Progress #297，2026-11-28）
- 14 個事件節點均通過唯一 ID／順序、來源登錄、參與者 roster 與 location index 端點檢查。
- 日期精度測試通過：relative_order／month_or_season／unknown 事件 date 必須 null；只有 exact_date／holiday_date 可填日期。
- 首次測試發現一筆交誼廳地點 ID 未登錄，已修正；霍格華茲特快車新增為場景參考地點，仍不宣稱路線已知。
- Agent Review Progress #297 PASS：34 JSON、54 tests、29 原始物件互動測試；NPC 40/40、catalogue 83/83 來源索引命中。
- 地點 connections 與移動耗時仍未解決，RT-A09-02 保持開啟。

### 原著事件參與者精修（2026-11-28）
- 將劇情相關角色與實際現場參與者分開：巨怪事件不列 Quirrell；活板門地下最後對峙不列 Dumbledore。
- 新增後續醫療翼場景，記錄 Harry 醒來後與 Dumbledore 的談話，並明確禁止將談話揭露提前同步至其他 NPC。
- 時間線由 14 個事件節點擴充至 15 個；精確日期仍只限有來源的節點。

### 15 節點事件時間線紅隊修正與 CI 驗收（Agent Review Progress #309）
- 事件參與者經章節複查：移除巨怪事件的 Quirrell、地下最後對峙的 Dumbledore；新增醫療翼後續談話場景。
- 時間線共 15 個事件節點，34 JSON、54 tests、29 原始物件回歸通過；Validate simulation data #151 PASS。
- 日期精度與地點／人物端點測試通過；未解路線圖與逐日校曆仍列 P1。
