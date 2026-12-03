# 地點導航與路線解析

`scripts/location_navigation.py` 提供有向、來源受限的最短時間路徑查詢。路線只來自 `database/locations.json` 中明確的 `connections`，不會由 spatial_group、地點名稱、父子關係或地理常識自動生成邊。

## Connection edge schema

```json
{
  "edge_id": "EDGE-EXAMPLE",
  "target_id": "target-location-id",
  "traversal_type": "corridor|staircase|door|passage|outdoor_path|moving_staircase",
  "duration_minutes": 3,
  "status": "verified|canon_confirmed|simulation_rule|player_custom|unverified",
  "source_ids": ["SRC-..."],
  "requires_access": false,
  "access_granted": null,
  "closed": false,
  "is_moving_staircase": false,
  "movement_state": null,
  "valid_dates": ["1991-09-01"],
  "duration_source_status": "simulation_rule",
  "duration_note": "estimated duration; not a canon travel time"
}
```

- 每條可用邊都必須有來源／規則 ID；`verified`／`canon_confirmed` 邊還必須使用可追溯的原著或官方來源，不能拿模擬規則冒充正典。
- 邊為有向；不自動推定雙向通行。若兩方向皆可走，資料需分別記錄。
- duration 必須是正整數。若邊含 `valid_dates`，查詢必須提供完全相符的 `simulation_date`；未提供日期或日期不符時不會通行。\n- `duration_source_status=simulation_rule` 的時間是模擬估時，不是原著旅行時間；`duration_note` 必須說明估時性質。未驗證、封閉、門禁未授權、移動樓梯未確認對齊的邊不會被使用。
- 找不到路徑時回傳 `no_verified_route`，不以「同一棟城堡」或同一 spatial group 當捷徑。
- `audit_location_graph` 與 `scripts/audit_location_graph.py` 會統計地點、邊、可用邊與錯誤；CLI 可用 `python scripts/audit_location_graph.py --date 1991-09-01` 檢查指定日期。

## Route evidence gate

Before a route edge is treated as a project data record, `scripts/validate_location_routes.py` checks that its directed endpoints match a spatial-relation record, that the edge's school-year scope is a subset of the evidence scope, and that a simulation-rule duration cites the simulator route rules and includes a plain-language estimate note. Undated authorial supplements cannot authorize route edges.

## 現有資料狀態

目前索引有 42 個地點、7 個 spatial groups。只建立了兩條 PS7 場景限定邊：入口大廳 → 新生等候室 → 大廳，僅適用 1991-09-01；每段 1 分鐘是明確標記的 simulation_rule 估時，不是 canon travel time。\n\n未提供日期時，這兩條邊均不可用；`python scripts/audit_location_graph.py --date 1991-09-01` 才會顯示 2 條可用邊。其他年份、其他路線仍未知。不得把這個局部場景路徑宣稱為完整霍格華茲地圖。
