# Harry Potter GPT｜原版 ChatGPT 純對話模擬器

本專案將舊版 `Bonnie9981/Herry-potter` 的非網站內容移植到純 ChatGPT 對話版，並整理成 A+B 架構：世界資料庫 + 多次獨立遊戲存檔，以及具自主性的 NPC 世界模擬。

## 先讀這些文件

1. [新版正式執行契約](engine/MASTER_GAMEPLAY_CONTRACT.md)：實際主持遊戲時的完整操作規則。
2. [舊版原始完整主持指令](original/docs/霍格華茲模擬器完整指令.md)：逐字原始來源，不得以新版摘要取代。
3. [逐檔移植與差異稽核](docs/FILE_BY_FILE_COMPARISON.md)：舊版與新版的來源、排除範圍、差異及未完成項。
4. [自我反思與紅隊規則](engine/SELF_REFLECTION.md)：每回合 QA、修正與回歸測試。
5. [資料模板](database/entity_templates.json)：玩家、NPC、天賦、技能、咒語、魔藥、物品、關係、任務、事件欄位。
6. [獨立模擬存檔模板](saves/SIM-TEMPLATE.json)：每次遊戲複製一份並改用新 SIM ID。
7. [多 Agent 審查制度](docs/AGENT_TEAM.md)：九個專業審查角色、缺陷分級與交付規範。
8. [內部開發進度](.project-internal/AGENT_PROGRESS.md)：開局門檻、已知風險與修正日誌。
9. [獨立紅隊複查](docs/agent-reviews/A09-independent-red-team.md)：獨立驗收與未解缺陷。
10. [1991-1992 NPC 參考人物檔](database/npc_reference_profiles.json)：40 位人物的身份、公開資訊與資料缺口；30 位已連結官方人物補充來源。
11. [NPC 逐條事實庫](database/npc_fact_records.json)：人物事實、來源與時間範圍。
12. [NPC 公開關係網](database/npc_relationship_reference.json)：17 條有來源證據的親屬、朋友及職務關係；不等同動態好感度。
13. [NPC 家族網](database/npc_family_network.json)：Weasley、Potter／Dursley、Malfoy、Longbottom 的來源可追溯親屬關係；非 roster 親屬標記為場外參考。
14. [NPC 行為參考](database/npc_behavior_reference.json)：只納入有來源支持的部分行為證據，未知人格欄位保留空白。
15. [NPC 知識隔離政策](database/npc_knowledge_policy.json)：知識取得來源、時間、信心、秘密揭露與傳聞傳播規則。
16. [1991-1992 世界事件時間線](database/world_event_timeline_1991-1992.json)：第一集 15 個章節級事件節點，保留日期精度與 NPC 知識隔離。
17. [1991-1992 科目資料庫](database/lesson_catalogue_1991-1992.json)：13 門科目的課程範圍、教師、技能、代表性單元與安全限制。
18. [NPC 狀態種子](database/npc_state_bootstrap_1991-1992.json)：40 位人物的 self-only 身分基線；由 SIM runtime 實例化後才成為 SIM-local active records。
19. [NPC 個體知識矩陣](database/npc_knowledge_matrix_1991-1992.json)：只預置 self-only 知識，沒有跨 NPC 或劇情秘密授權。
20. [NPC 日常節奏框架](database/npc_daily_routine_framework.json)：通用活動階段，不虛構鐘點或個人行程。
21. [NPC 知識事件引擎](engine/NPC_KNOWLEDGE_ENGINE.md)：明確目擊、一對一轉述、秘密授權與敘事知識閘門。
22. [NPC 日程解析器](engine/NPC_SCHEDULER.md)：解析已來源化的個別日程，處理例外與衝突；模擬規則必須由當前 SIM 明確啟用，未知時不推測角色位置。
23. [場景感知解析器](engine/SCENE_PERCEPTION.md)：僅根據逐 NPC 明確視聽證據授予觀察；未知視線、遮蔽、注意力或聲音條件一律 fail-closed。
24. [NPC 行動規劃器](engine/NPC_ACTION_PLANNER.md)：持久行動只接受明確目標、已解析日程與有證據的前置條件；場景內短期反應另依有界自主協定。
25. [地點導航與路線解析](engine/LOCATION_NAVIGATION.md)：以來源化有向邊查找最短時間路線；日期限定邊須提供日期，且每條邊必須對齊空間證據與估時來源。
26. [地點證據紀錄](database/location_evidence_records.json)：逐條保存位置關係線索、來源與時間範圍；二手地圖重建不會自動成為正典路線。
27. [位置原著章節定位稽核](database/location_primary_locator_audit.json)：10 條位置證據的章節 audit，9/10 條已直接檢視原著文本；保留後續年份旁證、作者補充與未解推論。
28. [空間關係資料庫](database/location_spatial_relations.json)：15 條有來源的場景移動／空間關係，含適用學年；不含虛構座標、耗時，也不自動授權導航。
29. [空間關係解析契約](engine/LOCATION_SPATIAL_RELATIONS.md)：依模擬學年過濾原著空間證據，不把場景移動直接變成可走路線。
30. [導航邊驗證器](scripts/validate_location_routes.py)：驗證每條實際路線都對齊原著空間關係、適用學年與模擬估時規則。
31. [1991-09-01 開場場景時間線](database/scene_timeline_1991-09-01.json)：PS7 八個依序事件，記錄入校、分院、晚宴與葛來分多塔抵達；不建立 live state。
32. [開場場景與知識橋接契約](engine/OPENING_SCENE_TIMELINE.md)：把 Percy 對 Harry 的一對一報告交給 NPC 知識引擎，並保留 hearsay 與非持久狀態邊界。
33. [開場場景主持資料包](engine/HOST_SCENE_CONTEXT.md)：把原著場景、人物參考檔、事件位置與逐事件知識狀態編譯成主持可查詢資料；不建立持續性 NPC 狀態。
34. [咒語部分目錄](database/spell_catalogue.json)：保留 62 條部分索引，已有 6 條原著章節定位，另有 8 條官方補充來源交叉核對；官方補充不等於角色已學會。
35. [魔藥部分目錄](database/potion_catalogue.json)：保留 21 條具名藥劑；PS8 的 Cure for Boils 與 Draught of Living Death 只填入原文明示材料／操作，不補完整配方。
36. [魔藥部分配方契約](database/potion_system.json)：分開已知材料、觀察操作、順序限制與未知完整步驟。\n37. [有界 NPC 自主行動協定](engine/NPC_AUTONOMY_PROTOCOL.md)：允許當前場景短期反應；推論預設不持久化，不創造秘密或知識傳播。\n38. [NPC 自主政策資料](database/npc_autonomy_policy.json)：四種行動來源、未知狀態規則、玩家介入分支與持久化門檻。\n39. [SIM runtime 契約](engine/SIM_RUNTIME.md)：建立 SIM-local NPC states、推進世界時鐘、評估已明確登錄的課表並阻止瞬移。\n40. [SIM runtime 實作](scripts/simulation_runtime.py)：初始化 40 筆 NPC records、保存 SIM clock 與追加非劇情系統事件；不覆寫既有存檔。

## 核心架構

- `original/`：111 個舊版非網站原始檔案快照，保存舊版內容與路徑。
- `database/`：新版世界資料、人物／能力模板、NPC 參考人物檔／事實庫／關係網／狀態種子／知識矩陣／日常節奏框架、天賦目錄、部分咒語與魔藥目錄、1991-1992 科目目錄及霍格華茲制度索引、來源登錄。
- `engine/`：新版正式執行契約、回合規則、自我反思，以及 NPC 知識／日程／場景感知／行動規劃／有界自主／SIM runtime／地點導航與開場場景主持資料包契約。
- `saves/`：每次模擬獨立存檔；`SIM-TEMPLATE.json` 是空白模板。`scripts/simulation_runtime.py` 可在新路徑建立 SIM，不會覆寫既有檔案。
- `tests/`：品質門檻與原版測試來源。

## 核心規則

- 直接進入霍格華茲遊玩，不是提示詞產生器。
- 自由行動，不受固定選項限制；玩家保有重大選擇權。
- 40 筆 NPC 參考人物可初始化為 SIM-local active records；未知位置、活動、日程、目標、秘密、記憶及動態關係一律保持 unknown。時鐘可推進，但 NPC 不會因時鐘推進而瞬移。
- 天賦 0–100、基礎能力、知識、熟練度、當下狀態及實際表現分開。
- 已恢復的咒語、魔藥與物件逐項追蹤；未核實或未收錄項目明確標記缺口。允許自創魔法，但須有條件、限制、代價與測試。
- 不預設通用 MP。
- 原著、推論、模擬規則、玩家自訂 AU 分層標記。
- 每次模擬彼此獨立；洛夏 SIM-001 不得污染新遊戲。
- 不依賴額外付費 API。聊天不會自動寫回 GitHub，需明確提交存檔。

## 移植與整合狀態

- [x] 舊版非網站原始檔案保存至 `original/`。
- [x] 原始主持指令及核心系統規格整合為新版正式執行契約。
- [x] 天賦目錄、施法效果型態、魔藥製作能力結構化。
- [x] 玩家／NPC／咒語／魔藥／物件／任務／事件模板建立。
- [x] 多次模擬獨立存檔模板建立。
- [x] QA 門檻與紅隊回歸基線建立。
- [x] 將原版物件互動情境回歸測試接入新版 CI；29 項測試已實際通過。
- [ ] 逐條轉換完整紅隊 RT-01～RT-15 為可執行測試。
- [x] 建立 1991-1992 參考人物名冊與 40 筆人物參考檔（30 筆連結官方人物補充來源）、32 筆人物事實、17 條公開關係邊、13 門科目目錄、48 個地點索引、10 條逐項位置證據、15 條來源化空間關係、9 條僅適用 1991-09-01 的 PS7 場景路線（非完整路線圖）、霍格華茲制度參考庫、62 條咒語與 21 條具名魔藥部分目錄；目前已有 6 條咒語與 2 條魔藥材料紀錄附原著章節定位；來源引用已納入 CI。
- [ ] 補齊完整 1991–1992 地點路線、來源化個人日程、NPC 目標／離屏自主行動與事件執行器、完整百科及其餘原著核對。\n- [x] 建立 SIM-local NPC 初始化與世界時鐘 runtime；40 筆參考 NPC 可初始化為未知狀態，支援 deterministic clock advance、排程評估與不瞬移保護。
- [x] 為 10 條位置證據建立原著章節 audit；9/10 條已直接檢視原著文本，未直接檢視項保留為推論／方法論，不升格為已確認路線。
- [x] 新增 15 條年份受限的空間關係；這些不是導航邊，未填座標與耗時，路線圖仍保持 fail-closed。
- [ ] 補齊原 GPT Builder 未匯出的 Knowledge 附件（若有）。
- [ ] 恢復圖書館第一事件完整 GPT 對話原文（目前未找到）。

## 自動化品質狀態

- GitHub Actions：資料驗證、Agent 進度檢查、存檔遷移、世界資料及原始物件互動測試均已實際執行。
- 最新已確認通過：Agent Review Progress #822 PASS；42 JSON、216 新版 tests、29 原始物件回歸；SIM runtime 專項 12 tests PASS；有界 NPC 自主政策與開場場景主持資料包均通過。
- 這些測試只證明已涵蓋的資料與規則樣本，不代表完整世界模擬已完成。

**重要：** 原始檔案保存、系統規則整合與開場場景資料包可執行，不等於全年 NPC 自主世界、完整百科或所有主持情境已完成。未核實內容必須保留未知狀態，不得冒充正典或已驗證成果。

## 網站內容排除

網站 HTML/CSS/JS、Three.js、UI、網站場景與材質、Pages 部署、網站專用 NPC 導演程式、美術交接與網站協作流程不屬於本專案。
