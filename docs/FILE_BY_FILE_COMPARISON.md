# 舊版 → 新版逐檔移植與差異稽核

最後核對：2026-11-28  
來源：`Bonnie9981/Herry-potter` 的 `main`；目的：`Bonnie9981/Herry-potter-gpt` 的 `main`。

## 結論

舊版非網站原始檔案已逐檔讀取，111 個原始檔已保存至新版 `original/`，保留原始路徑與內容。新版不再只是 20 個初始檔案的簡化骨架，已建立正式執行契約、結構化天賦／施法／魔藥資料、實體模板、獨立存檔模板、品質門檻與資料驗證 workflow。

**仍須區分三個層次：**
1. 原始來源保存：111 個檔案已保存。
2. 規則整合：核心 GPT 主持規則與系統規格已整合至新版執行契約。
3. 完整遊戲內容及自動化驗收：尚未完成；世界百科逐條擴充、完整 NPC 資料、原版物件情境 CI 遷移及 RT-01～RT-15 自動測試仍在待辦。

## 逐類比對

| 舊版範圍 | 原始保存 | 新版整合 | 剩餘差異 |
|---|---|---|---|
| 完整 GPT 主持指令 | `original/docs/霍格華茲模擬器完整指令.md` | `engine/MASTER_GAMEPLAY_CONTRACT.md` | 新版整合契約是可執行重整，不取代原文；逐條驗收仍需完成 |
| 回合檢查與自我反思 | 原始文件保存 | `engine/SELF_REFLECTION.md` | 尚需將所有檢查轉為自動化測試 |
| 紅隊 RT-01～RT-15 | 原始報告保存 | `tests/quality_gates.json` 建立 12 個品質門檻 | RT-01～RT-15 尚未逐條轉成可執行測試 |
| 模擬引擎／世界狀態 | 原始規格保存 | `engine/SIMULATION_RULES.md`、`database/entity_templates.json` | 仍需完成世界事件及 NPC 批次資料匯入 |
| NPC 自主性 | 原始 NPC 模型保存 | `database/npcs.json`、`database/entity_templates.json` | 完整逐人角色卡、行程與秘密資料未建立 |
| 天賦系統 | 原始目錄保存 | `database/talent_catalogue.json` | 目錄已結構化；個別模擬角色分數需於開局建立 |
| 施法系統 | 原始規格保存 | `database/casting_profiles.json`、`database/magic_system.json` | 咒語逐筆資料仍需補齊來源與限制 |
| 魔藥系統 | 原始規格保存 | `database/potion_system.json` | 魔藥配方與批次條目仍需逐筆核對 |
| 物件互動及五個情境 | 原始規格、JSON、執行器及測試保存 | 新版模板及 QA 門檻已建立 | 原版情境執行器仍需改路徑並接入新版 CI |
| 霍格華茲與科目 | 原始檔保存 | 世界／模組索引已連結來源 | 課表、教授、學生、校務與年代資料尚未全部結構化 |
| 世界觀、咒語、魔藥、魔杖 | 原始檔保存 | 系統索引與施法／魔藥模型已建立 | 百科內容仍需逐筆整理與正典來源驗證 |
| 生物、植物、物件 | 原始索引保存 | 模組索引已建立 | 原始資料本身不完整，需擴充 |
| SIM-001 洛夏 | 原始存檔完整隔離保存 | 新版空白存檔模板不含洛夏資料 | 洛夏只作歷史模擬與隔離測試 |
| QA 程式與 workflow | 原始程式保存 | 新版新增 `scripts/validate_data.py` 與 `.github/workflows/validate-data.yml` | 新版 workflow 尚未取得 GitHub Actions 實際通過結果 |
| 網站 UI／Three.js／部署／網站美術協作 | 不移植 | 明確排除 | 符合純 ChatGPT 對話版範圍 |

## 新版已建立的核心檔案

- `engine/MASTER_GAMEPLAY_CONTRACT.md`：新版正式遊戲執行契約。
- `engine/SIMULATION_RULES.md`：每回合執行摘要。
- `engine/SELF_REFLECTION.md`：自我反思、紅隊與回歸檢查。
- `database/talent_catalogue.json`：舊版天賦目錄結構化資料。
- `database/casting_profiles.json`：施法表現向量與效果型態。
- `database/potion_system.json`：魔藥製作能力與批次品質。
- `database/entity_templates.json`：玩家、NPC、天賦、技能、咒語、魔藥、物件、關係、任務、事件與待處理變更模板。
- `database/simulation_modules.json`：各系統模組與原始來源索引。
- `saves/SIM-TEMPLATE.json`：獨立模擬空白存檔。
- `tests/quality_gates.json`：品質驗收門檻。
- `scripts/validate_data.py`：JSON、必要檔案、天賦欄位、存檔隔離與引用檢查。
- `.github/workflows/validate-data.yml`：資料變更時自動執行驗證。

## 已排除的網站內容

網站 HTML/CSS/JS、Three.js、UI、網站場景與材質、Pages 部署、網站專用 NPC 導演程式、美術交接與網站協作流程不移植。排除清單依舊版實際路徑及用途判定，不以資料夾名稱粗略排除整個 docs。

## 驗證結果與限制

- 逐檔抽查：原始完整主持指令與新版保存檔內容一致。
- 五個原始物件情境 JSON：均可解析且與舊版一致。
- 新版 14 個主要 JSON：均成功解析。
- 已新增 GitHub Actions 驗證 workflow，但本次尚未取得 workflow 執行結果，不能宣稱 CI 已通過。
- 原始檔案保存不等於原始百科完整；舊版自身已標示部分資料為索引、摘要或待補。

## 下一階段工作順序

1. 把舊版五個物件情境執行器改寫／接線到新版路徑，將五個情境真正加入 CI。
2. 把 RT-01～RT-15 轉成具體可重現的測試案例。
3. 將舊版霍格華茲人物、地點、科目、咒語、魔藥、植物、生物逐筆轉為結構化資料，附來源層級與年代。
4. 建立模擬年份的 NPC 日程、目標、秘密、記憶與關係網，測試離屏世界推進。
5. 補回原 GPT Builder 若存在但未匯出的 Knowledge 附件；圖書館第一事件完整 GPT 對話原文目前未找到，不能用網站版代替。
6. 取得 GitHub Actions 真實執行結果，修正所有失敗後再宣告驗收通過。
