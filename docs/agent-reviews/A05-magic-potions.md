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
