# 舊版 → 新版逐檔移植與差異稽核

最後核對：2026-11-28
來源：`Bonnie9981/Herry-potter` 的 `main`；目的：`Bonnie9981/Herry-potter-gpt` 的 `main`。

## 結論

新版先前只有 20 個檔案，無法代表完整移植。這次已逐檔讀取舊版非網站內容，並將 **111 個原始文字／程式／JSON 檔**保留到新版 `original/`，保留原始路徑層級與內容，作為不可被新版整理稿覆蓋的來源快照。新版現有 `database/`、`engine/`、`saves/` 是 A+B 架構的整理層，不可冒稱逐字原稿。

## 逐類比對

| 舊版範圍 | 舊版內容 | 新版移植狀態 | 差異與後續 |
|---|---|---|---|
| `docs/霍格華茲模擬器完整指令.md` | 原始主持指令：開局問卷、角色、學院、魔杖、NPC、玩法、敘事、正式開局、存檔格式 | 已逐字保存於 `original/docs/` | 新版 `engine/SIMULATION_RULES.md` 是精簡重整版，不取代原文；下一步需整合其非網站規則 |
| `docs/模擬回合檢查清單.md` | 行動前／後／存檔前檢查 | 已保存 | 可納入新版每回合 QA |
| `docs/自我反思與修正流程.md` | 理解、預檢、執行、更新、反思、修正、回歸、核准 | 已保存 | 新版 `engine/SELF_REFLECTION.md` 已有對應流程，但需逐條核對差異 |
| `docs/高自由度模擬器紅隊與玩家品鑑.md` | RT-01～RT-15、玩家類型壓力測試、P0/P1/P2 | 已保存 | 新版尚未把全部紅隊項目轉成可執行測試 |
| `docs/霍格華茲資料庫完整度稽核.md` | 百科覆蓋率與模擬可用度、P0/P1/P2 缺口、來源規範 | 已保存 | 新版仍缺大量逐筆百科 |
| `global/systems/` | 模擬引擎、狀態模型、NPC 模型、角色成長、物件互動、天賦、施法、魔藥、5 個互動情境 | 已保存全部規格與 5 個 JSON 情境 | 新版有部分精簡對應；原始情境執行器和測試目前放在 `original/`，尚未接入新版 CI |
| `global/academics/` | 科目總覽及 13 個科目檔 | 已保存 | 尚未轉成新版結構化資料／課程實際排程 |
| `global/hogwarts/` | 學校、學院、1991-92 教職員／學生、課程、考試、地點、幽靈、魁地奇、校規、時間線 | 已保存 | 新版目前未建立對應完整資料庫；須保持年代鎖定與待核對標記 |
| `global/world/` | 正典來源、歷史、法律、政府與經濟 | 已保存 | 新版待轉為可查詢資料並補來源驗證 |
| `global/magic/` | 魔杖、咒語分類索引、魔藥分類索引與條目 | 已保存 | 新版 `database/magic_system.json` 僅有少量摘要，尚未涵蓋這些百科條目 |
| `global/creatures/`, `plants/`, `objects/` | 生物、植物、物件分類與條目規格 | 已保存 | 原版本身多為索引／模板，不是完整百科；不可誤報為已補完 |
| `simulations/SIM-001/` | 洛夏角色、天賦、家庭、寵物、物品、咒語、魔藥、關係、時間線、目前進度 | 已保存 | 僅作隔離測試／歷史存檔；不寫入通用 NPC 或玩家預設 |
| `scripts/`、`tests/` | 世界驗證、物件情境重播、NPC 測試與系統文件 QA | 已保存 | 目前保留在 `original/`，路徑相對於舊 repo；不能直接宣稱新版 CI 已執行 |
| `.github/workflows/world-quality.yml`、Issue templates | 非網站 QA 與回報流程 | 已保存 | workflow 原本以舊 repo 根目錄為工作目錄，尚未調整成新版可執行 |
| `docs/COLLAB.md`、網站入口審查、HTML/CSS/JS、Three.js、Pages workflow、網站貼圖產生流程、網站畫面素材 | 網站 UI／引擎／部署／美術協作 | 明確排除 | 不屬於本次純 ChatGPT 版移植 |

## 已移植原始檔案

原始檔案保存在 `original/`，以下依舊版路徑分類：

- `original/README.md`、`original/.gitignore`
- `original/docs/`：完整指令、回合檢查、自我反思、玩家指南、玩家回報、資料庫稽核、紅隊報告、開發進度
- `original/global/academics/`：科目索引與各科目
- `original/global/hogwarts/`：學校資料、歷史、人物、課程、地點、制度與活動
- `original/global/world/`：正典來源、歷史、法律、政府
- `original/global/magic/`：魔杖、咒語、魔藥
- `original/global/systems/`：完整模擬規格、天賦／施法／魔藥系統、五種互動情境
- `original/global/rules/`、`creatures/`、`plants/`、`objects/`
- `original/simulations/`：SIM-001 洛夏全套個人資料與續玩狀態
- `original/scripts/`、`original/tests/`、`original/.github/`：原版驗證程式、測試與非網站品質流程

## 已核對的排除清單

以下舊版路徑不搬入純對話新版：
- `docs/index.html`、`docs/game.js`、`docs/npc-preview.html`、`docs/prototype-2-5d.html)
- `docs/js/**)、`docs/assets/**)、`docs/vendor/**)、`assets/**)、`tools/**)
- `.github/workflows/pages.yml)、`generate-stone-texture.yml`、`generate-stone-wall-texture.yml`
- `docs/COLLAB.md)、`docs/遊戲入口Phase1紅隊審查.md)、`docs/.nojekyll)

## 重要差異與風險

1. **原始指令與新版規則並非同一份文件。** 原始指令內有較早的「每段提供可選行動」規則；其後附加的「最新優先規則：高自由度沙盒運作」明確優先，應按該優先序執行。新版必須保留這個版本關係。
2. 舊版原始文件同時包含原始 GPT 主持規則與後來網站開發文件。不能因為檔案位於 `docs/` 就全部納入或全部排除，必須依內容分類。
3. SIM-001 洛夏是既有個人模擬，不是 NPC 範本。不可把其滿級天賦、家庭、寵物、道具與時間線搬進共用資料。
4. 舊版資料庫自己也明確標示許多內容僅為摘要、索引或待核對。原樣移植不等於百科已完整，也不等於所有正典資訊已驗證。
5. `original/scripts/`、`original/tests/` 和 workflow 是來源快照，因其相對路徑仍指向舊版目錄，尚未直接接入新版 CI。
6. 舊版 NPC 自主性測試針對網站 `docs/js/npcs.js`，測的是網站原創 NPC 導演系統；該 JS 已排除，因此該測試只能作為來源證據，不應直接視為新版 GPT NPC 自主性測試。

## 下一階段

- 逐條把完整指令中仍有效的純 GPT 規則合併進新版引擎，並保留原始版本與來源標記。
- 將原版全球資料逐類轉成新版可引用的結構化資料，先處理人物／地點／課程／咒語／魔藥／物件。
- 將五個互動情境測試移植至新版 CI，修正相對路徑後實際執行。
- 建立紅隊項目對照表，將 RT-01～RT-15 對應到新版規格、資料欄位與測試。
- 針對所有新舊規則衝突建立決策紀錄，不擅自改寫原版。
