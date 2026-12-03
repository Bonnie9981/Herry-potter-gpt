# 場景感知解析器

`scripts/scene_perception.py` 將外部提供的、逐 NPC 感官證據整理成可交給 `apply_observation` 的知識項目。

## 輸入契約

每筆 observer evidence 必須明確指定 `npc_id` 與 claims。視覺 claim 必須同時提供：
- `modality: "sight"`
- `attention_confirmed: true`
- `timing_overlap_confirmed: true`
- `line_of_sight_clear: true`
- `visual_obstruction: false`

聽覺 claim 必須同時提供：
- `modality: "hearing"`
- `attention_confirmed: true`
- `timing_overlap_confirmed: true`
- `audibility_confirmed: true`
- `sound_obstruction: false`

任何欄位缺失、未知或不是明確的布林值時，該 claim 都不會被授予。事件 participants、相同 location_id、角色距離或場景敘述本身均不會自動授予觀察知識。

## 輸出與串接

`observations_by_npc` 只包含通過條件的 claims，並保留 direct_observation / direct_hearing 管道。呼叫端可將每位 NPC 對應的清單傳給 `scripts.npc_knowledge.apply_observation`。被拒絕項目附有原因，方便除錯。

## 明確限制

本版本不是物理／聲學模擬器。它不計算座標、視線、距離、牆壁、音量、注意力或時間重疊；它只驗證呼叫端是否提供完整且明確的證據。位置圖與遮蔽物資料未完成前，不可把此解析器描述成自動感知系統。未提供證據時採 fail-closed。
