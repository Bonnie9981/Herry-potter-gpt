# Harry Potter GPT — Original ChatGPT Edition / Database Successor

本專案移植的是**原版 ChatGPT 純對話霍格華茲遊戲**的非網站內容，並升級為 A+B 資料庫架構。不是網站遊戲，也不是提示詞產生器。

## 核心架構：A + B

- **世界資料庫**：世界規則、時間、地點、課程、物品、事件與人物。
- **遊戲存檔**：玩家狀態、時間、課程進度、物品、關係、事件與待處理變更。
- **NPC 獨立模擬**：NPC 有自己的日程、目標、秘密、記憶、關係及資訊來源；玩家不在場時世界仍推進。
- **高自由魔法系統**：天賦 0–100；知識、熟練度、當下表現分開；允許自創咒語與魔藥。
- **自我反思與紅隊審查**：發現矛盾、分析因果、提出修正、紅隊檢查、重新測試；使用者保留最終決策權。

## 原版可恢復內容

詳見 `docs/ORIGINAL_GPT_RECOVERED_SPEC.md`。目前可恢復的原版系統包含角色狀態、需求、心理、技能、關係、日期、天氣、課表、經濟、任務、事件、線索、生物、植物、魔法、物品互動及跨回合存檔。

已恢復的原型地點清單：圖書館、大廳、庭院、移動樓梯廊、魔咒學教室、溫室、交誼廳、黑湖。

## 重要：來源完整性

本次能恢復的是舊對話中的設計決策與摘要，**不是原始自訂 GPT Instructions 的逐字匯出**。完整 Instructions、Knowledge 附件、資料表、NPC 詳細名冊、魔法公式及圖書館首事件劇情尚未取得。缺口見 `docs/MIGRATION_GAPS.md`。

不把網站版畫面、HTML/CSS/JS、Three.js、網站引擎整合內容混入原版 GPT。素材盤點見 `docs/ASSET_MIGRATION_AUDIT.md`。

## 目錄

```
database/
  schema.json
  world.json
  npcs.json
  locations.json
  magic_system.json
  simulation_modules.json
saves/
  README.md
  current-game.json
engine/
  SIMULATION_RULES.md
  SELF_REFLECTION.md
docs/
  ORIGINAL_GPT_RECOVERED_SPEC.md
  MIGRATION_GAPS.md
  ASSET_MIGRATION_AUDIT.md
tests/
  roxia_isolated_test_case.json
```

## 不額外消耗 API 的使用方式

GPT 直接讀取／使用本 repository 中已提供的資料，不依賴額外付費 API。GitHub 是版本化資料來源；聊天中的遊戲事件不會自動寫回 GitHub，存檔變更必須產生差異並明確保存，不能假裝自動持久化。
