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
  "source_ids": [],
  "requires_access": false,
  "access_granted": null,
  "closed": false,
  "is_moving_staircase": false,
  "movement_state": null
}
```

- `verified`／`canon_confirmed` 邊必須有來源 ID；`simulation_rule`／`player_custom` 是明確標記的模擬規則或玩家自訂路線，不可冒充原著地圖。
- 邊為有向；不自動推定雙向通行。若兩方向皆可走，資料需分別記錄。
- duration 必須是正整數。未驗證、封閉、門禁未授權、移動樓梯未確認對齊的邊不會被使用。
- 找不到路徑時回傳 `no_verified_route`，不以「同一棟城堡」或同一 spatial group 當捷徑。
- `audit_location_graph` 會統計地點、邊、可用邊與錯誤。

## 現有資料狀態

現有索引有 38 個地點、7 個 spatial groups，但 connections 全部為空。因此目前只能驗證路線引擎，不可計算實際霍格華茲路線或移動時間。這是資料缺口，不以臆測補線。
