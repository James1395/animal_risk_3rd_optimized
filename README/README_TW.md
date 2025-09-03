# readme_tw.md

## 專案說明（v12）
- **模組整併**：將舊有 `pbi0xx.py` 重構為 5 個功能模組：  
  `core_foundation.py`, `map_layers.py`, `geo_regions.py`, `ui_filters.py`, `mock_data.py`
- **匯入更新**：全面移除 `pbi.pbi0xx` 路徑，改用新模組名稱。
- **文件補齊**：所有函式皆有 **Google Style** 的**日文 docstrings**（本檔提供繁中說明）。
- **相容性**：各檔首行加入 `from __future__ import annotations`，避免語法錯誤。

## 執行
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 模組概觀
- `pbi/core_foundation.py`：頁面骨架、基準日、色盤
- `pbi/map_layers.py`：底圖、網格、機率熱圖（Plotly）
- `pbi/geo_regions.py`：都道府縣／北海道分區選擇 UI
- `pbi/ui_filters.py`：物種／預測天數／時段 UI 與地域工具
- `pbi/mock_data.py`：在沒有實資料時，合成**可重現**的機率（穩定亂數＋快取）

---

## 函式參考（詳細）

> 註：例子多以 **Streamlit + Plotly** 為主；需要時請在你的環境安裝 `plotly`, `pandas`, `numpy`, `pyproj`, `shapely` 等套件。

### 1) `pbi/core_foundation.py`

#### `render_frame(title: str = "獣害予測BIツール")`
- **功能**：在頁面上方輸出標題，並回傳一個 **Streamlit 容器**（可在其內放置後續 UI）。
- **為什麼要用**：讓所有協作人員把 UI 放在一致的容器中，避免布局分散。
- **使用注意事項**
  - 建議將所有 `st.*` 內容包在回傳的容器內，版面較穩定。
  - 標題維持日文（照現行規格）。
- **簡單例子**
  ```python
  import streamlit as st
  from pbi.core_foundation import render_frame

  c = render_frame("獣害予測BIツール")
  with c:
      st.info("這裡是你的操作區塊")
  ```

#### `_today_jst() -> datetime.date`（內部）
- **功能**：回傳日本時區（JST）的「今日日期」。 
- **為什麼要用**：基準日的預設值一律以日本時間為準，避免跨時區誤差。
- **使用注意事項**：僅提供「日期」；若需時分秒，請自行處理。
- **簡單例子**
  ```python
  from pbi.core_foundation import _today_jst
  base = _today_jst()  # e.g., datetime.date(2025, 1, 10)
  ```

#### `list_base_dates(max_items: int) -> list[str]`
- **功能**：從今天起往回產生 `YYYY-MM-DD` 字串清單（新→舊）。
- **為什麼要用**：讓日期選單/查詢條件可快速切換最近 N 天。
- **使用注意事項**：`max_items >= 1`；數量太大會讓選單冗長。
- **簡單例子**
  ```python
  from pbi.core_foundation import list_base_dates
  options = list_base_dates(7)  # 最近 7 天
  ```

#### `color_scale_blue_purple() -> list[list[float | str]]`
- **功能**：回傳 Plotly 用的藍→紫色盤（0→1）。
- **為什麼要用**：將機率或強度以連續色帶呈現，低值偏藍、高值偏紫。
- **使用注意事項**：輸入數值請先裁切到 `[0,1]`，避免顏色映射異常。
- **簡單例子**
  ```python
  from pbi.core_foundation import color_scale_blue_purple
  scale = color_scale_blue_purple()
  ```

---

### 2) `pbi/map_layers.py`

#### `japan_basemap() -> plotly.graph_objects.Figure`
- **功能**：建立日本全圖的底圖（`carto-positron`，零邊界）。
- **為什麼要用**：標準化底圖，確保大家在一致的地理背景上疊加圖層。
- **使用注意事項**：此底圖供疊加（網格/熱圖/標記）；若要調整樣式，可在回傳 Figure 上再行修改。
- **簡單例子**
  ```python
  import streamlit as st
  from pbi.map_layers import japan_basemap

  st.plotly_chart(japan_basemap(), use_container_width=True)
  ```

#### `_iter_cells(bounds_m, cell_size_m: float)`（內部）
- **功能**：在「公尺座標系」的邊界（bbox）中，依 `cell_size_m` 逐格產生 `(col, row, polygon)`。
- **為什麼要用**：1km 網格的基礎迭代器（內部流程使用）。
- **使用注意事項**：僅適用於 **UTM 等公尺座標**；經緯度（度）請先轉換。
- **簡單例子**（僅示意）
  ```python
  from pbi.map_layers import _iter_cells
  # bounds_m = (min_x, min_y, max_x, max_y) in meters
  for col, row, poly in _iter_cells(bounds_m=(0,0,2000,2000), cell_size_m=1000):
      pass
  ```

#### `_utm_crs_for_lon(lon: float) -> pyproj.CRS`（內部）
- **功能**：依經度選擇對應的 UTM 區（北半球）。
- **為什麼要用**：將經緯度場景穩定地轉成公尺座標，便於計算網格與距離。
- **使用注意事項**：南半球不在本工具處理範圍內。
- **簡單例子**
  ```python
  from pbi.map_layers import _utm_crs_for_lon
  crs = _utm_crs_for_lon(139.76)
  ```

#### `_make_transformers_for_bbox(min_lon, min_lat, max_lon, max_lat) -> tuple[callable, callable]`（內部）
- **功能**：建立 WGS84（度）↔ UTM（公尺）雙向轉換器。
- **為什麼要用**：確保以公尺單位進行網格生成與面積計算。
- **使用注意事項**：bbox 應合理（min < max），否則轉換會出錯。
- **簡單例子**
  ```python
  from pbi.map_layers import _make_transformers_for_bbox
  to_m, to_deg = _make_transformers_for_bbox(139.5, 35.4, 139.9, 35.8)
  ```

#### `_mesh_core_cached(min_lon, min_lat, max_lon, max_lat, km_step, padding_km)`（內部）
- **功能**：依 bbox、解析度（km）、邊界 padding（km）產生「網格 polygon features」與「中心點清單」，並以 LRU 快取。
- **為什麼要用**：同樣輸入時可重用結果，減少重算。
- **使用注意事項**：輸入參數變動會失去快取命中；請避免在同一次互動中頻繁切換解析度。

#### `make_mesh_for_bbox(min_lon, min_lat, max_lon, max_lat, km_step, padding_km) -> tuple[dict, pandas.DataFrame]`
- **功能**：回傳 1km 等級的 **網格 GeoJSON** 與 **中心點 DataFrame**（欄位包含 `cell_id,row,col,lat,lon`）。
- **為什麼要用**：後續的機率合成與熱圖繪製都是以「網格」為單位。
- **使用注意事項**：`km_step` 太小會造成大量格子，繪圖/計算變慢；請依展示需求折衷。
- **簡單例子**
  ```python
  from pbi.map_layers import make_mesh_for_bbox
  geojson, centers = make_mesh_for_bbox(139.5, 35.4, 139.9, 35.8, km_step=1, padding_km=2)
  ```

#### `grid_lines_from_mesh(mesh_geojson: dict) -> tuple[tuple[list[float], list[float]], tuple[list[float], list[float]]]`
- **功能**：從網格 GeoJSON 萃取「直向/橫向」格線座標，用於 Scattermapbox 線圖層。
- **為什麼要用**：在熱圖上疊加格線，有助於判讀每格範圍。
- **使用注意事項**：大量格線會增加繪圖負擔，可酌量抽稀。
- **簡單例子**
  ```python
  from pbi.map_layers import grid_lines_from_mesh
  (lon_v, lat_v), (lon_h, lat_h) = grid_lines_from_mesh(geojson)
  ```

#### `_norm(x: pandas.Series) -> pandas.Series`（內部）
- **功能**：將數值裁切到 `[0,1]`。
- **為什麼要用**：搭配色盤與熱圖時，避免出現無效或爆量值。
- **使用注意事項**：若資料分布極端，建議先做縮放/標準化再丟進來。

#### `plot_probability_heatmap(mesh_geojson, probs_df, center_lat, center_lon, colorscale, opacity=0.9, show_grid_outline=False, grid_outline_width=0.5, min_prob=0.0, center_label="中心") -> plotly.graph_objects.Figure`
- **功能**：以 **Choroplethmapbox** 繪製「每格機率」熱圖；可選擇疊加格線/中心點。
- **為什麼要用**：清楚表現空間上的高/低風險區塊。
- **使用注意事項**
  - `probs_df` 必須至少包含 `['cell_id','prob']`。
  - 建議在繪圖前先使用 `min_prob` 篩掉低值噪音。
  - `colorscale` 請搭配 `[0,1]` 值域（例：`color_scale_blue_purple()`）。
- **簡單例子**
  ```python
  import pandas as pd
  from pbi.core_foundation import color_scale_blue_purple
  from pbi.map_layers import plot_probability_heatmap

  # 假設你已取得 mesh_geojson 與 centers（含 cell_id）
  probs_df = pd.DataFrame({"cell_id": centers["cell_id"], "prob": 0.1})  # 全部 0.1（示例）
  fig = plot_probability_heatmap(
      mesh_geojson=geojson,
      probs_df=probs_df,
      center_lat=35.68,
      center_lon=139.76,
      colorscale=color_scale_blue_purple(),
      min_prob=0.05,
      show_grid_outline=True
  )
  ```

---

### 3) `pbi/geo_regions.py`

#### `prefecture_selector() -> str`
- **功能**：顯示都道府縣下拉（預設：東京都），回傳所選名稱（字串）。
- **為什麼要用**：決定後續要生成的 bbox、網格與熱圖。
- **使用注意事項**：請把此選擇放在頁面流程較前段，避免後續需要重算。
- **簡單例子**
  ```python
  import streamlit as st
  from pbi.geo_regions import prefecture_selector

  pref = prefecture_selector()
  st.write("你選的是：", pref)
  ```

#### `hokkaido_split_selector(prefecture: str) -> str | None`
- **功能**：若前一步選「北海道」，此函式會顯示「道南/道央/道北/道東」的細分選擇；其他都道府縣則回傳 `None`。
- **為什麼要用**：北海道幅員廣，細分可更精確定位與視覺化。
- **使用注意事項**：非北海道時不要依賴此回傳值，因為會是 `None`。
- **簡單例子**
  ```python
  from pbi.geo_regions import hokkaido_split_selector

  part = hokkaido_split_selector(pref)
  ```

---

### 4) `pbi/ui_filters.py`

#### `species_selector() -> str`
- **功能**：顯示「熊／鹿／猪」的物種選擇（回傳**日文標籤**）。
- **為什麼要用**：後續資料篩選、模型/合成機率的條件依據。
- **使用注意事項**：請記錄使用者選擇，以便與地域條件合併判斷。
- **簡單例子**
  ```python
  from pbi.ui_filters import species_selector
  species = species_selector()  # 例如回傳 "熊"
  ```

#### `_load_presence_override() -> dict[tuple[str,str], bool]`（內部）
- **功能**：讀取 `data/species_presence.json`，載入「地域×物種」生息覆蓋設定。
- **為什麼要用**：允許針對特定區域修正預設生息/不生息。
- **使用注意事項**：不存在的檔案會回傳空字典；請在上層函式做容錯。

#### `is_species_present(prefecture: str, hokkaido_part: str | None, species_jp: str) -> bool`
- **功能**：依「預設對照 + 覆蓋設定」判斷該地域是否存在該物種。
- **為什麼要用**：避免在不生息區域畫出無意義的風險結果。
- **使用注意事項**：`species_jp` 使用日文（和 UI 一致）。
- **簡單例子**
  ```python
  from pbi.ui_filters import is_species_present
  ok = is_species_present("北海道", "道東", "熊")
  ```

#### `_load_bbox_override() -> dict[str, tuple[float,float,float,float]]`（內部）
- **功能**：讀取 `data/pref_bboxes.json`，提供地域 bbox 覆蓋。
- **為什麼要用**：避免通用 bbox 不精準的情況，手動修正顯示區域。

#### `get_pref_bbox(prefecture: str, hokkaido_part: str | None) -> tuple[float,float,float,float]`
- **功能**：取得地域的 bbox（優先使用覆蓋設定）。
- **為什麼要用**：提供 `make_mesh_for_bbox()` 的輸入。
- **簡單例子**
  ```python
  from pbi.ui_filters import get_pref_bbox
  min_lon, min_lat, max_lon, max_lat = get_pref_bbox(prefecture=pref, hokkaido_part=part)
  ```

#### `clamp_horizon(days: int) -> int`
- **功能**：把預測天數限制在 `[1, 30]`。
- **為什麼要用**：避免輸入天數過大/過小導致流程或圖面不可用。
- **使用注意事項**：請在 UI 端與後端都做限制，雙保險。

#### `normalize_time_of_day(value: str) -> str`
- **功能**：將各式時段表達（含 AM/PM 等）正規化為「午前 / 午後」。 
- **為什麼要用**：與 UI、合成/模型邏輯使用一致的日文標籤。
- **使用注意事項**：傳入空字串或未知值時會回傳預設（實作視程式而定）。

---

### 5) `pbi/mock_data.py`

> 此模組在**沒有實際資料**時，提供「可重現」的**擬似機率**，以利前端流程串接與 Demo。

#### `fetch_data(species: str, base_date: str, time_of_day: str, horizon_days: int) -> pandas.DataFrame | None`
- **功能**：資料來源擴充點；目前預留，預設回 `None`。
- **為什麼要用**：日後接上真實資料（DB/API/檔案）時在此實作。
- **使用注意事項**：請回傳含模型/合成所需欄位的 DataFrame；若無法取得資料則回 `None`。

#### `model_predict(features: pandas.DataFrame) -> pandas.Series | None`
- **功能**：模型推論擴充點；目前預留，預設回 `None`。
- **為什麼要用**：接上訓練好的模型，輸出 `prob` 機率列。
- **使用注意事項**：回傳 `pd.Series`，索引需與輸入對齊；若無模型則回 `None`。

#### `_stable_seed(*parts) -> int`（內部）
- **功能**：將輸入元素（如物種、日期、時段等）連接後取 SHA-256，產生**決定性**亂數種子。
- **為什麼要用**：讓同條件下的擬似機率每次都相同，便於重現與比對。
- **使用注意事項**：輸入元素順序會影響種子；請保持一致。

#### `_ids_hash(cell_ids: pandas.Series) -> str`（內部）
- **功能**：針對 `cell_id` 欄位計算 MD5，作為快取鍵的一部分。
- **為什麼要用**：若網格沒變，就能重用已計算的擬似機率。

#### `_rng_cached(n: int, seed: int, ids_hash: str) -> numpy.ndarray`（內部）
- **功能**：以 LRU 快取與 Beta 分佈產生 `[0,1]` 的擬似機率；混入少量 0 以凸顯稀少區域。
- **為什麼要用**：提供看起來合理的空間分布，避免全均勻或全隨機。
- **使用注意事項**：`n` 應與格子數一致；否則會引發對齊問題。

#### `synth_probabilities(cells_df: pandas.DataFrame, species: str, base_date: str, time_of_day: str, horizon_days: int, data_df: pandas.DataFrame | None = None) -> pandas.DataFrame`
- **功能**：回傳含 `['cell_id','prob']` 的 DataFrame。優先使用 `data_df`；若缺，嘗試 `fetch_data` → `model_predict`；若仍無，則依 `_stable_seed` 產生決定性亂數合成機率。
- **為什麼要用**：在無資料/無模型下，仍可完整串起 UI 與地圖視覺化流程。
- **使用注意事項**
  - `cells_df` 至少要有 `cell_id` 欄位；行數需與網格中心點一致（或自行對齊）。
  - 若你接上真實資料/模型，請確保回傳結構與欄位一致。
- **簡單例子**
  ```python
  import pandas as pd
  from pbi.mock_data import synth_probabilities

  # centers 來自 make_mesh_for_bbox 的第二個回傳值
  probs_df = synth_probabilities(
      cells_df=centers,
      species="熊",
      base_date="2025-01-01",
      time_of_day="午前",
      horizon_days=7,
      data_df=None  # 無真實資料時
  )
  # -> DataFrame: ['cell_id','prob']
  ```

---

## 常見整合流程（參考）

```python
import streamlit as st
import pandas as pd
from pbi.core_foundation import render_frame, color_scale_blue_purple
from pbi.geo_regions import prefecture_selector, hokkaido_split_selector
from pbi.ui_filters import species_selector, get_pref_bbox
from pbi.map_layers import make_mesh_for_bbox, plot_probability_heatmap
from pbi.mock_data import synth_probabilities

c = render_frame("獣害予測BIツール")
with c:
    pref = prefecture_selector()
    part = hokkaido_split_selector(pref)
    species = species_selector()

min_lon, min_lat, max_lon, max_lat = get_pref_bbox(pref, part)
geojson, centers = make_mesh_for_bbox(min_lon, min_lat, max_lon, max_lat, km_step=1, padding_km=2)

probs_df = synth_probabilities(
    cells_df=centers,
    species=species,
    base_date="2025-01-01",
    time_of_day="午前",
    horizon_days=7,
    data_df=None
)

fig = plot_probability_heatmap(
    mesh_geojson=geojson,
    probs_df=probs_df,
    center_lat=centers["lat"].mean(),
    center_lon=centers["lon"].mean(),
    colorscale=color_scale_blue_purple(),
    min_prob=0.05,
    show_grid_outline=True
)

st.plotly_chart(fig, use_container_width=True)
```
