# A05 首輪審查：魔法與魔藥

- 日期：2026-11-28
- 檢查範圍：database/magic_system.json、database/casting_profiles.json、database/potion_system.json、original/global/systems/casting/、original/global/systems/potions/、original/global/magic/
- 結論：FAIL（規則層完整度較高，百科條目仍未達可逐項主持程度）

## 已確認
1. magic_system 已分開天賦、知識、熟練度、當下狀態及單次表現，並拒絕通用 MP。
2. casting_profiles 提供多種咒語效果型態及按型態選用的表現維度。
3. potion_system 有製作能力、批次品質及禁止捏造配方規則。
4. 原始咒語／魔藥資料 README 明確標示索引不完整；目前 structured index 不等於逐項百科。

## 缺陷
### A05-01｜P1｜咒語百科無法保證逐條查到效果與反制
證據：casting_profiles 是效果評估維度，不是完整咒語目錄；原始 spells 索引也註明未完整。影響：主持者可能在場景中臨時補效果。修正：逐項建立 spell record，含來源定位、效果、前置、限制、反制、證據狀態；未核對項目標 unverified。
### A05-02｜P1｜魔藥配方與材料流程資料不足
證據：potion_system 是製作規則索引，不能替代每種藥劑的配方與步驟。影響：材料、順序、火候與副作用只能猜測。修正：只從保存的原始條目及可靠來源匯入配方；不完整配方標 partial，不自行補齊。
### A05-03｜P2｜跨分類標籤缺少一致的條目欄位
證據：spell_entry 有 category，但沒有 tags/source_locator/verification_status 的完整一致規格。影響：同一咒語跨防禦、移動、治療等用途時索引不易維護。修正：加 tags、source_locator、verification_status，保留原始 category。

## 建議
先建立逐條來源可追溯 schema 與匯入流程，不要以「條目數量」作為品質指標。
## 修正追蹤（2026-11-28）
- 新增 62 條咒語／特殊技巧及 21 條具名魔藥的結構化部分目錄，支援跨分類標籤及 source_ids。
- 魔藥 ingredients/method_steps 維持空白，通用解毒劑、毒物及未核實名稱列為 unresolved category，不補造配方。
- 新增目錄唯一 ID、來源引用及禁止虛構配方測試，CI 通過。
- **仍 FAIL：** 目錄來源多數尚無原著章節定位，且原始索引本身不完整；配方與反制細節需逐條查證。


### 來源行號索引補強（2026-11-28）
- 新增 `scripts/build_source_index.py`，依每筆條目 source_ids 掃描對應原始專案文件，輸出檔案路徑、行號與原文片段。
- 首次執行 82/83 命中；紅隊檢視發現唯一未命中是英文 `Animagus` 與原始索引中文別名「阿尼馬格斯」不一致，已補 `source_aliases` 並讓索引器支援別名。
- GitHub Actions #122 已驗證 83/83 咒語／魔藥條目皆可定位到 repo 內原始來源行。
- **仍 FAIL：** 這些是專案內部來源行，不是小說卷冊章節／頁碼；目錄仍為部分索引，魔藥完整配方仍未核實。

 
### 原著逐項核對補強（2026-11-28）
- **Alohomora：** PS9《The Midnight Duel》直接描寫 Hermione 對上鎖的門施咒，門鎖發出聲響後門打開。條目已修正為「開啟上鎖門鎖」，並明確不推論能破解所有魔法防護。
- **Wingardium Leviosa：** PS10《Hallowe'en》直接描寫 Flitwick 教一年級學生使物件飛起；包含揮杖動作與發音要求，Hermione 使羽毛懸浮。條目已補原著章節與一年級課堂脈絡，能力上限仍未知。
- **Cure for Boils：** PS8《The Potions Master》直接點名 dried nettles、snake fangs、horned slugs、porcupine quills；可觀察操作為稱量、研磨、燉煮；明確順序限制是先將坩堝移離火源再加入 porcupine quills。未補份量、完整順序、溫度、時間或攪拌方式。
- **Draught of Living Death：** PS8 只明示 powdered root of asphodel 與 infusion of wormwood 的關係；條目只記兩項已命名成分，不補成完整配方。
- 新增 primary source locator 與 inspection note；potion_system 新增 partial_recipe_contract，將已知材料、觀察操作、順序限制與完整步驟分開。
- **仍 FAIL：** 其餘大部分咒語／魔藥仍缺原著章節定位；上述兩種魔藥仍不是完整配方，不能用於宣稱已完成百科。

- Agent Review Progress #715、Validate simulation data #353 PASS；41 JSON、183 tests、29 原始物件互動回歸通過；spell/potion primary locator tests PASS。
- 目前只有 Alohomora、Wingardium Leviosa、Cure for Boils、Draught of Living Death 四筆有原著章節定位；其餘 62/21 部分目錄仍待逐項核對，完整配方仍未恢復。A05 維持 FAIL。

 
### 課程交叉索引（2026-11-28）
- 將 Wingardium Leviosa 連結到 1991 年萬聖節前後 Flitwick 的一年級漂浮咒實作課（PS10）。
- 將 Cure for Boils 連結到 Snape 的一年級實作課（PS8）；Draught of Living Death 僅列為 Snape 的理論講解案例，不誤標為學生實作。
- lesson_catalogue 的課堂 evidence 保留日期精度：PS10 可定位到萬聖節，PS8 只定位到開學第一週、日期未知；兩者均不補精確上課時間。
- 新增測試檢查課程—咒語／魔藥 ID、教師與原著來源交叉引用。

 
### 第二批咒語原著定位（2026-11-28）
- **Expelliarmus：** CoS11《The Dueling Club》直接示範 Snape 繳械 Lockhart；Harry 之後也用來繳械 Malfoy。
- **Tarantallegra：** CoS11 直接描寫 Harry 的雙腿不受控制地跳動。
- **Finite Incantatem：** CoS11 直接描寫 Snape 解除 Tarantallegra 的效果；仍不宣稱是萬能反咒。
- **Lumos：** CoS16 直接描寫 Harry 在黑暗通道中點亮魔杖。
- 咒語目錄目前 6/62 條具原著章節定位；魔藥目錄 2/21 條具原著章節定位。每筆定位均附線上檢視本限制，不填版本頁碼。
- CI Agent Review Progress #737、Validate simulation data #365 PASS；41 JSON、184 tests、29 原始物件回歸通過。A05 仍 FAIL，未核對項目不可臨場補造效果或配方。
