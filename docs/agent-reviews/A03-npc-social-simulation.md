# A03 首輪審查：NPC 社會模擬

- 日期：2026-11-28
- 檢查基準：development/agent-review-system，流程建立後 HEAD 4cc80e2857dd927639e0db9a1e66e5bae3ef6dfc
- 結論：FAIL（規格有方向，實際資料與知識來源結構尚未落地）

## 檢查範圍
database/npcs.json、database/entity_templates.json 的 npc_entry、original/global/systems/npc-model.md、engine/MASTER_GAMEPLAY_CONTRACT.md 第 4 節。

## 已確認
1. database/npcs.json 的 npc_records 為空；檔案同時明確說明空陣列不代表世界沒有 NPC。
2. NPC 通用模板已有公開形象、目標、需求、恐懼、盲點、行程、目前位置、記憶與關係等欄位。
3. NPC 規格要求知識來源、親眼目擊、聽聞、錯誤信念與秘密保密條件。
4. 目前 NPC 模板的 confirmed/beliefs/unknown/witnessed_events/heard_information/secrets 均是未定義結構的陣列；memory 也是空陣列，沒有強制 provenance 欄位。
5. NPC 規格是通用模板，並未提供逐人完整 roster 或依年份有效的初始行程。

## 缺陷
### A03-01｜P1｜NPC 知識來源未被 schema 強制
- 證據：database/entity_templates.json npc_entry.knowledge 各欄位是空陣列，沒有 source_event_id、source_person_id、channel、observed_at、reliability、inference_basis。
- 影響：規則雖要求 NPC 不全知，但資料結構允許記錄一個沒有來源的「知道」；長期模擬容易發生秘密外洩。
- 修正：把知識改為結構化 knowledge_item；每筆含 claim、knowledge_type、source_type、source_id、acquired_at、reliability、confidence、is_secret、disclosure_conditions。

### A03-02｜P1｜記憶沒有可追溯事件與衰退／誤解欄位
- 證據：npc_entry.memory 是未定義陣列；原始 npc-model 要求記錄角色解讀與變化。
- 影響：無法區分親見記憶、二手傳聞、錯誤記憶與後續修正。
- 修正：建立 memory_entry 模板，包含 event_id、recorded_at、source_kind、perceived_details、interpretation、confidence、emotional_salience、decay_policy、corrections。

### A03-03｜P1｜缺少可用的 NPC 初始 roster
- 證據：database/npcs.json npc_records=[]；資料庫完整度稽核指出學生名單非完整 roster，且教授職務須按年份記錄。
- 影響：NPC 自主生活只能臨場即興，難以保證出場合理性、年級與任職年代。
- 修正：按模擬年份先建立核心角色 roster；每筆角色卡附年代、角色狀態來源、公開資訊與私密主持資料隔離。不可一次捏造全校名單。

### A03-04｜P2｜日程缺少時段衝突與行動持續時間模型
- 證據：schedule 為自由陣列，沒有固定時間格式、重複規則、地點可達性或衝突處理。
- 影響：NPC 可能同時上課與出現在其他地點。
- 修正：schedule_entry 加入 start/end、recurrence、location_id、activity、priority、exceptions、source_status。

## 測試缺口
- 同一秘密只由 A 知道，B 未被告知，B 不得在對話中使用。
- NPC 親眼目擊後形成錯誤解讀，不能被其他 NPC 自動同步。
- 玩家整日不介入，NPC 仍按日程推進目標且留下事件紀錄。
- NPC 不可在移動耗時不足時跨城堡瞬移。

## 建議下一步
先完善 knowledge_item、memory_entry、schedule_entry schema，並建立 3–5 個核心 NPC 的可追溯試驗資料；不要直接生成整個學校名冊。

## 修正追蹤（2026-11-28）
- NPC 模板新增結構化 knowledge_item、memory_entry、schedule_entry 及來源／秘密規則。
- 新增 1991-1992 年代限定參考名冊：17 位教職員、23 位學生；不當作完整全校名冊，也不直接建立 active state。
- 新增秘密來源、推論依據、行程衝突測試；新版 CI 通過。
- **狀態調整：PASS WITH NOTES。** 待選定實際 SIM 年代後，再建立活躍 NPC 狀態、逐人日程與私密資料。


## 第二輪：人物資料庫擴充（2026-11-28）
- 新增 `database/npc_reference_profiles.json`：依 1991-1992 參考名冊建立 40 筆人物參考檔（17 位教職員、23 位學生），分開身份、公開事實、來源摘要、資料缺口；不建立 active state。
- 新增 `scripts/build_npc_reference_index.py`：依 roster source_aliases，將 40 位人物逐名定位到 repo 原始人物索引的檔案行號，輸出 `build/npc-reference-index.json`。此 locator 只證明名稱在專案索引中的位置，不代表人物整份傳記已核實。
- 新增 `database/npc_fact_records.json`：32 筆逐條人物事實，使用官方 Wizarding World 補充資料與 1991-1992 專案索引交叉引用；每筆含 time_scope 與 narrative_use，避免將全系列回顧資料提前套入 1991-1992。
- 新增 `database/npc_relationship_reference.json`：13 條有來源證據的公開關係／職務邊與 2 個群組；不把同院、同姓自動當親密關係，也不把公開關係當成信任／好感數值。
- 官方補充資料來源已登錄為 official_supplement，與 book_primary_source 分層；尚未取代原著逐章定位。
- **A03 結論維持 PASS WITH NOTES：** 參考人物資料層已建立；活躍 NPC 狀態、逐人私人知識／秘密、可信日程、關係事件演變仍待選定 SIM 年代後建立。
- 12 位核心 NPC 的 profile 補充行為證據也已綁定來源與時間範圍；新增 source index、fact provenance、relationship endpoint 與 profile-roster consistency tests；最新 CI 驗收中。

### NPC 資料庫自動驗收結果（Agent Review Progress #185，2026-11-28）
- 29 個 JSON 檔驗證通過。
- 40/40 roster NPC 均找到專案來源文件行號，0 unresolved；這只驗證姓名索引可追溯。
- 新版 37 tests PASS；原始物件互動 29 tests PASS。
- 人物 fact records 與 relationship graph 的來源／端點測試通過。
- A03 維持 PASS WITH NOTES：活躍狀態、私人知識與日程仍未實作，這輪完成的是 reference data layer。

### 第二輪資料擴充 CI（Agent Review Progress #201，2026-11-28）
- 29 JSON 檔驗證通過；NPC 名冊來源行定位 40/40，0 unresolved。
- 新版 38 tests PASS；原始物件互動 29 tests PASS。
- 核心人物 fact records 擴充至 32 筆，公開關係／職務圖擴充至 13 條邊；12 位核心人物的補充行為證據均綁定來源與時間範圍。
- A03 維持 PASS WITH NOTES：尚未建立 active NPC state、角色私人日程與可持續演變的動態關係。

## 第三輪：家族網、行為證據與個體知識隔離（2026-11-28）
- 新增 `database/npc_family_network.json`：建立 34 條有官方補充來源的親屬關係邊，涵蓋 Weasley、Potter／Dursley、Malfoy、Longbottom 家庭；非 roster 親屬標記為 offstage_reference，不會自動成為活躍 NPC。
- 新增 `database/npc_behavior_reference.json`：9 位核心 NPC 的行為參考摘要逐筆綁定來源與時間範圍；空白目標／恐懼／衝突反應維持 unknown，不把全系列回顧當作 1991 年固定人格。
- 新增 `database/npc_knowledge_policy.json`：強制知識個體化，要求 acquisition channel、事件／人物／文件來源、取得時間、信心與揭露範圍；秘密、傳聞、推論及玩家行動均有隔離規則。
- 新增 7 項測試，檢查家族圖端點／來源、roster 與 offstage 狀態、行為主張來源與時間範圍、知識欄位及秘密隔離規則。
- 本輪只建立 reference graph 與 knowledge policy；尚未替任何 NPC 建立 active knowledge、私密秘密持有人、真實日程或自主決策狀態。CI 尚待本次提交觸發後驗收。

### CI 紅隊回饋與即時修正（Agent Review Progress #256）
- 首次測試發現兩個資料契約問題：Ginny 在 1991-1992 尚未入學，不能標記為當學年 roster NPC；雙胞胎的 habits 使用純文字，未附 provenance。
- 修正：Ginny 改為 offstage_reference；Fred／George 惡作劇習慣改為帶來源與時間範圍的 claim object；Draco 的無來源 social_approach 暫時清空。
- 失敗測試暴露的資料契約已修正，等待下一次 CI 複驗。

### 第三輪：知識契約落地至執行驗證器（2026-11-28）
- `scripts/state_integrity.py` 現在不只檢查「有沒有來源」，也檢查 acquisition channel、knowledge_type、inference_basis、秘密揭露條件及 confidence 範圍。
- `entity_templates.json` 與 `npc_knowledge_policy.json` 的 knowledge item 欄位已對齊，並將 reference database refs 掛接到 NPC／world 資料入口。
- dry-run 曾因測試 NPC knowledge 未填 acquisition_channel 失敗；補齊 fixture 後通過。
- 新增兩項 validator regression tests；Agent Review Progress #275 PASS：33 JSON、50 tests、29 原始物件互動回歸；40/40 NPC locator、83/83 catalogue source locator。
- **A03 結論：PASS WITH NOTES。** 知識資料結構與驗證器已落地；仍未建立實際 NPC active knowledge、個人日程與離屏自主決策。

## 第四輪：NPC 初始狀態與個體知識基線（2026-11-28）
- 新增 40 位 roster NPC 的狀態種子，但刻意標記為 `reference_seed_not_live`：未選定實際 SIM 起始時間前，current location、activity、condition、private goals、memory、relationships 與 personal schedule 不可填值。
- 新增 self-only knowledge matrix：每人只預置自己可直接知道的身份／職務／學院／年級；未授權任何跨 NPC 知識或劇情秘密。世界資料庫中存在某秘密不代表角色知道。
- 新增學生／教職員 coarse daily-routine framework；只記活動階段，不給未核實的鐘點。原始 timetable policy 也明示完整週課表無法由小說還原。
- 新增 5 項 bootstrap 測試，並直接呼叫 `validate_npc_record` 檢查所有種子能通過執行期 NPC 契約。
- **A03 結論仍為 PASS WITH NOTES。** 這是狀態初始化和知識邊界的基礎，不是 NPC 已能離屏自主生活；下一步需做事件驅動知識傳播與 NPC action scheduler。

### 第四輪 CI 驗收（Agent Review Progress #331，2026-11-28）
- 37 JSON files validated；新版 60 tests PASS；原始物件互動 29 tests PASS；NPC source index 40/40、catalogue source index 83/83。
- 首次 CI 暴露 routine test 對 staff/student 套用同一階段數的錯誤；修正角色別門檻後全數通過。
- 6 項 bootstrap 測試確認 40 人 roster 對齊、狀態未假裝 live、self-only knowledge 有 provenance、無跨 NPC／秘密授權、routine 無虛構鐘點，並通過 runtime validator。
- A03 仍 PASS WITH NOTES：事件驅動知識傳播、秘密持有人與離屏自主排程器仍未實作。

## 第五輪：事件驅動知識引擎與回歸驗收（2026-11-28）
- 新增 `scripts/npc_knowledge.py`，以事件 ID 與明確 perception list 建立觀察；事件參與者不會自動看到／聽到所有細節。
- 一對一報告必須有 sender 已持有該 claim；recipient 只記錄為 reported/hearsay，且保留 source_person_id、source_event_id 與取得時間。
- 秘密轉述預設拒絕；需逐次明確授權，並限制在 recipient_only。無自動群體廣播或 transitive propagation。
- `knowledge_access` 提供敘事端的 epistemic framing，避免將傳聞當成客觀事實。
- 新增 8 項知識傳播測試；Agent Review Progress #340 PASS：37 JSON、69 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；mechanics dry-run PASS。
- **A03 維持 PASS WITH NOTES。** 尚未實作自動視線／聽力模型、事件場景 perception resolver、秘密持有人資料與離屏 NPC 行動排程。

## 第六輪：NPC 日程解析器與 CI（2026-11-28）
- 新增 `scripts/npc_scheduler.py`，只使用已驗證或明確配置的 schedule entry；沒有資料回傳 unknown，不視為 free。
- 支援 once/daily/weekly、exceptions、明確地點欄位；同優先級衝突回傳 conflict，未提供 location_id 不會猜位置。
- 8 項測試涵蓋 recurrence、例外、來源狀態、衝突及 unknown 行為。
- Agent Review Progress #347 PASS：37 JSON、77 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；dry-run PASS。
- A03 仍 PASS WITH NOTES：目前 40 位 NPC 個人日程尚未填入，location graph／移動耗時尚未接入解析器；此輪完成 scheduler，不代表 NPC 已開始自主生活。


## 第七輪：場景感知解析器紅隊驗收前紀錄（2026-11-28）
- 新增 `scripts/scene_perception.py`，以逐 NPC、逐 claim 的明確證據判定視覺或聽覺感知是否成立。
- 視覺需 attention、timing、line_of_sight_clear=true、visual_obstruction=false；聽覺需 attention、timing、audibility_confirmed=true、sound_obstruction=false。缺少任一條件都不授予知識。
- 解析器不以 participants、location 相同或角色距離推定目擊；通過的輸出保留 direct_observation / direct_hearing，可交給知識事件引擎。
- 新增測試覆蓋視聽通道、未知視線／可聽性、遮蔽、注意力、時間重疊、重複 observer 與無位置推論。
- Agent Review Progress #367 PASS：37 JSON、91 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；dry-run PASS。Validate simulation data #175 PASS。
- 新增整合測試確認通過的感知可寫入 NPC knowledge，遭拒的感知不會流入知識庫；confidence 與秘密揭露條件也先行驗證。
- **A03 維持 PASS WITH NOTES。** 解析器目前只是保守 evidence gate，不是幾何／聲學模擬；沒有 location graph、座標與遮蔽物資料，不能聲稱 NPC 已能自行感知場景。


## 第八輪：NPC 行動規劃器紅隊檢查（2026-11-28）
- 新增 `scripts/npc_action_planner.py`，候選行動必須綁定已解析 schedule_id、NPC 已記錄目標、明確位置與 required knowledge。
- unknown／conflict schedule、未知前置條件、無 evidence reference、未授權知識、未記錄目標與不可信行動來源均被阻擋。
- verified／canon_confirmed 行動需 source_ids；候選平手回傳 conflict；planner 不會修改 NPC、時間或世界狀態。
- 新增 15 項測試，包含純函式無副作用檢查。
- Agent Review Progress #391 PASS：37 JSON、107 tests、29 原始物件互動回歸；NPC 40/40、catalogue 83/83；dry-run PASS。Validate simulation data #186 PASS。
- 16 項行動規劃測試確認未知日程、未記錄目標、缺少前置證據、位置不一致、未知知識及不可信 action source 均會阻擋；最高優先權平手不任意選擇，planner 不修改輸入狀態。
- **A03 維持 PASS WITH NOTES。** 這不是完整自主 agent：候選 action 仍需由已知目標／規則生成，且現有 NPC 缺少 live state、真實行程與位置圖。


## 第九輪：地點導航與移動前置條件審查（2026-11-28）
- 盤點原始地點索引：38 locations、7 spatial groups、0 explicit connections；原始 `locations.md` 為分類性索引，不含可計算完整路線。
- 新增 directed weighted route resolver 與 graph audit；只有具來源 ID 的可信 edges 可用。不得從同群組、父子關係或地點命名推定鄰接。
- 門禁、封閉、移動樓梯 alignment 未確認均 fail-closed；不推定雙向通行。
- 新增測試涵蓋最短路徑、方向、未驗證邊、無來源、封閉與門禁。
- Agent Review Progress #443 PASS；Validate simulation data #210 PASS。38 JSON、125 tests、29 原始物件互動回歸通過；9 location evidence records 驗證；NPC 40/40、catalogue 83/83；dry-run PASS。
- 真實圖仍為零邊，無法提供霍格華茲路線或時間；位置證據只作研究索引，沒有授權路線。A03 維持 PASS WITH NOTES。


## 第十輪：位置證據庫審查（2026-11-28）
- 新增 9 條逐項 location evidence records，將二手研究者整理的空間線索保留為待原著核對的證據，不寫成 canon adjacency。
- 所有記錄明確標示 source type、time_scope、verification_status 與 route_usable=false；醫療翼跨年份位置差異不得回填 1991-1992。
- 導航系統保持零真實邊，直到 primary book locator 或官方來源足以支持每一段路線。
- 新增 validator 與 4 項測試；CI 驗收待跑。A03 維持 PASS WITH NOTES。


## 第十一輪：位置證據與原著 locator 時間閘門（2026-11-28）
- A03 依賴場景位置／感知輸入；本輪為 9 條位置線索增加候選原著章節定位，但未將二手地圖推論寫成路線。
- PS8 動態階梯、GOF17／GOF21 空間細節、CS13／OP32 醫療翼描述分別保留原始年份；不得用後續學年資訊初始化 1991–1992 NPC 的位置知識。
- 史萊哲林連通線索仍無原著定位；小前室與新生等候室的空間身份也未證明相同。
- 在位置圖仍為零邊、NPC current location 未建立前，scene perception resolver 不可對真實 NPC 自動生成目擊／聽聞事件。Agent Review Progress #468 PASS、Validate simulation data #226 PASS；locator audit 9/9、131 tests、29 原始物件回歸通過。A03 維持 PASS WITH NOTES。

 
## 第十二輪：原著位置證據拆分與空間關係輸入（2026-11-28）
- 位置 evidence 已修正：魔藥學地牢位置與入口大廳路線不再混為一談；廚房走廊與赫夫帕夫入口關係保留作者補充來源；史萊哲林交誼廳地下位置採 CS12 1992–1993 時間範圍。
- 新增四個空間節點與 8 條時間化 spatial relations，但這些不會自動生成 NPC current_state.location_id 或觀察者名單。
- 場景感知上游仍須提供明確的逐 NPC sight/hearing evidence；目前沒有幾何、遮蔽、注意力及活動位置模擬，不能讓 NPC 自動「看見」同場事件。
- Agent Review Progress #520、Validate simulation data #252 PASS；139 tests、29 原始物件回歸通過；42 nodes、8 spatial relations、0 navigation edges。A03 維持 PASS WITH NOTES；沒有將後續學年位置回填到 1991–1992。

 
## 第十三輪：NPC 場景前的學年空間證據查詢（2026-11-28）
- 新增 school-year-aware spatial resolver，場景敘事可按模擬年份查詢可用空間證據；不得把 1994–1995 的入口大廳路徑當成 1991–1992 NPC 的已知環境。
- Undated authorial supplement 會保留時間不確定標籤，不會直接成為 NPC 的當前位置或記憶。
- Resolver 不會建立 NPC current location、perception evidence 或 movement event；上游仍需真實 active state、移動與幾何／聲學證據。
- Agent Review Progress #543、Validate simulation data #265 PASS；145 tests、29 原始物件回歸；dry-run 確認 1991–1992 spatial evidence scope 不洩漏後續年份資料。A03 維持 PASS WITH NOTES。

 
## 第十四輪：日期限定路線與場景位置輸入（2026-11-28）
- 新增 PS7 入校場景兩段有向路線，僅適用 1991-09-01；模擬器可在該場景將玩家從 Entrance Hall 導入 Great Hall。
- 路線每段 1 分鐘是 simulation_rule 估時，不是正典耗時；導航必須提供精確日期，不能把它延伸成全年通道。
- dry-run 驗證 1991-09-01 可走、1991-09-02 不可用；沒有因此建立 NPC 當前位置或觀察者清單。
- CI #576／#282 PASS：150 tests、29 原始物件回歸；A03 維持 PASS WITH NOTES，NPC live state／個人日程／幾何感知仍未完成。

 
## 第十五輪：導航邊與場景證據一致性（2026-11-28）
- 新增 route evidence validator，確保模擬器使用的每條路線都有同方向、同端點、同學年範圍的空間證據；不讓 undated supplement 或後續年份資料替 1991–1992 NPC 建立位置事實。
- CI #592／#291 PASS：157 tests、29 原始物件回歸；兩條 PS7 日期限定路線通過 evidence validator。
- A03 維持 PASS WITH NOTES：此功能只驗證路線資料，不會自行建立 NPC current location、日程、感知或記憶。

 
## 第十六輪：葛來分多肖像密碼與 NPC 場景授權（2026-11-28）
- 新增 PS7 場景從 Great Hall 到葛來分多肖像入口、再進入 Gryffindor Tower 的日期限定路線。
- 密碼門只因 PS7 中 Percy 已向該批新生提供密碼而在該場景授權；不得把此授權複製給其他 NPC、其他日期或其他學院學生。
- 場景路徑中的 10 分鐘與肖像通過 1 分鐘都是模擬估時，不是 canon time；NPC 仍須有自己的知識與 access state 才能套用。
- CI #623／#307 PASS：162 tests、29 原始物件回歸；A03 維持 PASS WITH NOTES，沒有自動建立任何 NPC 的當前位置或密碼知識。

 
## 第十七輪：PS7 入校場景位置序列（2026-11-28）
- 新增 1991-09-01 黑湖登船岸邊、地下港口、城堡陰影草地、正門石階、橡木正門五個位置節點與五段移動證據，連接既有入口大廳、等候室、大廳與葛來分多肖像入口。
- 完整路徑是場景位置序列，不代表每個 NPC 都在同一船、同一時刻或已建立即時位置。名冊仍只是 reference roster。
- 路線 23 分鐘為 simulator estimate；角色進入葛來分多塔時仍須依場景確認 Percy 提供的密碼，不能把密碼授權複製給其他人。
- CI #664／#326 PASS：164 tests、29 原始物件回歸；A03 維持 PASS WITH NOTES，尚未生成任何 NPC active state 或 persistent location。

 
## 第十八輪：PS7 開場知識事件的 NPC 視角橋接（2026-11-28）
- 新增八事件開場時間線與 ephemeral knowledge bridge。Harry 只得到自己直接觀察到的教師外觀／注視與傷疤疼痛；Percy 的 Snape 身分說明只傳給 Harry。
- Percy 必須先有 source-backed claim 才能報告；Harry 收到的是 hearsay，不能在敘事中說成親自確認。Ron、Hermione與其他新生不會因同場而自動獲得此資訊。
- 場景時間線不生成 persistent NPC position、memory 或 active state。這些仍需玩家選定模擬開始點後另行建立。
- CI #694／#343 PASS：178 tests、29 原始物件回歸；dry-run 確認 Percy-to-Harry one-to-one hearsay。
- A03 維持 PASS WITH NOTES。
