# SIM 初始化與世界時鐘 Runtime

## 目的

將 1991-1992 NPC reference seed 真正實例化到獨立 SIM save，並提供可測試的世界時鐘推進。這不是完整 NPC 生活模擬：沒有證據的角色位置、日程、私人目標、記憶及關係值仍維持 unknown／空集合。

## 初始化契約

`scripts/simulation_runtime.py` 的 `initialize_simulation`：
- 只接受未啟動的 2.0.0 SIM template。
- 要求唯一的 `SIM-NNN` ID、玩家提供的世界日期時間與玩家角色名稱。
- 世界日期限制在 1991-09-01 至 1992-08-31；精確時間標記為 `player_custom`，不是原著正典時間。
- 將 reference roster 的 40 筆記錄實例化為 SIM-local NPC states。
- 所有 NPC 的位置、活動、個人課表、目標、記憶及動態關係初始仍未知／空白。
- 保留每位 NPC 原本的 self-only knowledge；不授予跨角色知識。
- roster 本身標示不完整，未列角色不代表不存在。
- 初始化事件是 save-system event（`in_world=false`），不冒充劇情事件。

CLI 範例（只輸出到指定新檔，不覆蓋原始 template 或現有存檔）：

```bash
python scripts/simulation_runtime.py \
  --simulation-id SIM-101 \
  --world-datetime 1991-09-01T20:00:00 \
  --player-name "Example Student" \
  --player-location-id great_hall \
  --output saves/SIM-101.json
```

## 時鐘推進契約

`advance_simulation(save, duration_minutes)`：
1. 只推進有效 SIM 的時鐘。
2. 逐位 NPC 評估已明確登錄且來源可信的 schedule。
3. 無適用課表時回傳 unknown；不將 unknown 當作自由時間。
4. 課表活動若在目前已知地點，才可更新活動。
5. 課表地點與目前位置不同時，回報 `blocked_location_transition_requires_route`，不瞬移。
6. 每次推進追加唯一的非劇情 clock event，並更新時間線。
7. 不自動建立記憶、知識、私人目標或關係變化。

## 尚未完成

- 來源化的個人課表及教師／學生例外。
- 有證據的路線、移動耗時與抵達事件執行器。
- 具明確啟用紀錄的 simulation-rule 日常需求與短期目標生成器。
- 多日場景事件觸發、衝突解決、存檔恢復與長時間紅隊測試。

因此本輪完成的是 SIM-local NPC state initialization + deterministic clock runtime，不代表完整全年離屏 NPC 自主生活已完成。
