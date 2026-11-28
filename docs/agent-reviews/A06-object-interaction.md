# A06 首輪審查：物件與環境互動

- 日期：2026-11-28
- 檢查範圍：original/global/systems/item-and-world-interaction.md、original/scripts/item_scenarios.py、original/tests/test_item_scenarios.py、database/entity_templates.json
- 結論：PASS WITH NOTES（核心舊版測試存在，但原先未接入新版 CI）

## 已確認
1. 原始規格定義物件類型、狀態、互動動詞、前置條件、耗時、消耗、痕跡及因果。
2. 舊版 deterministic item scenario engine 實作了可達性、前置條件、狀態變化、排程效果與 invariants。
3. 原始測試覆蓋門、書、坩堝、信件、寵物，包含阻擋、失敗、時間推進、物件持有者與數量檢查。
4. 原始測試檔原先位於 original/tests，未納入新版 workflow。

## 缺陷
### A06-01｜P1｜舊版物件測試沒有在每次 PR 自動執行
證據：舊 workflow 只跑新版 JSON validator，沒有呼叫 original/tests/test_item_scenarios.py。影響：物件互動程式回歸可能不被發現。修正：已在本工作分支 workflow 加入 `python -m unittest discover -s original/tests -p 'test_item_scenarios.py' -v`；待 Actions 實際執行。
### A06-02｜P2｜物件 schema 與舊版 deterministic engine 尚未共用
證據：engine 以 scenario JSON 驅動，而 database/entity_templates.item_entry 是通用欄位樣板。影響：正式存檔的物件狀態未必能直接送入 scenario engine。修正：後續定義 adapter／schema mapping，避免複製兩套狀態語意。

## 未確認
- 原始 scenario engine 是否已覆蓋所有舊版物件互動章節；本輪只確認測試與規格所列案例，不宣稱全物件完整。

## 修正
- CI 已加入原始物件互動測試步驟；待 PR workflow 結果確認。
## 修正追蹤（2026-11-28）
- 原始 deterministic object scenario suite 已納入 PR GitHub Actions。
- 最近一次 CI：29 tests PASS；新版資料／進度／遷移測試 23 tests PASS。
- **狀態維持 PASS WITH NOTES：** 正式存檔物件與舊版 scenario engine 的 adapter 尚未完成。
