# readme_en.md

## Overview (v12)
- **Consolidation** into 5 modules: `core_foundation.py`, `map_layers.py`, `geo_regions.py`, `ui_filters.py`, `mock_data.py`.  
- **Imports**: all `pbi.pbi0xx` references removed; use the new module names.  
- **Docs**: every function has Google-style **Japanese** docstrings; this README provides English guidance.  
- **Compat**: `from __future__ import annotations` is placed at each file’s top.

## How to run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Modules
- `pbi/core_foundation.py`: page frame, base dates, color scale  
- `pbi/map_layers.py`: basemap, mesh generation, probability heatmap  
- `pbi/geo_regions.py`: prefecture / Hokkaidō split selectors  
- `pbi/ui_filters.py`: species / horizon / time-of-day UI, region helpers  
- `pbi/mock_data.py`: synthetic probabilities (stable RNG + cache)

---

## Function reference (detailed)

### `pbi/core_foundation.py`

**`render_frame(title: str)`**  
Purpose: render the page title and return a Streamlit container for subsequent UI.  
Why: provides a consistent anchor so collaborators place UI in the same scoped container.  
Notes: add all widgets inside the returned container.  
Example:
```python
import streamlit as st
from pbi.core_foundation import render_frame
c = render_frame("Animal Risk BI")
with c:
    st.success("Ready.")
```

**`_today_jst() -> date`** (internal) — Today’s date in JST.  
**`list_base_dates(max_items: int) -> List[str]`** — `YYYY-MM-DD` dates from today backward.  
```python
from pbi.core_foundation import list_base_dates
choices = list_base_dates(7)
```
**`color_scale_blue_purple()`** — Blue→purple scale for `[0,1]` values (clip beforehand).

---

### `pbi/map_layers.py`

**`japan_basemap()`**  
Purpose: standardized basemap (`carto-positron`, zero margins).  
```python
import streamlit as st
from pbi.map_layers import japan_basemap
st.plotly_chart(japan_basemap(), use_container_width=True)
```

**`_iter_cells(bounds_m, cell_size_m)`** (internal) — Iterate meter-based grid cells `(col,row,polygon)`.  
**`_utm_crs_for_lon(lon) -> CRS`** (internal) — Pick UTM zone by longitude (north).  
**`_make_transformers_for_bbox(...)`** (internal) — Build WGS84↔UTM transformers.  
**`_mesh_core_cached(...)`** (internal) — LRU-cached mesh & centers.  

**`make_mesh_for_bbox(min_lon, min_lat, max_lon, max_lat, km_step, padding_km)`**  
Purpose: 1‑km mesh GeoJSON + centers DataFrame (`cell_id,row,col,lat,lon`).  
Why: consistent spatial unit for probabilities.  
```python
from pbi.map_layers import make_mesh_for_bbox
geojson, centers = make_mesh_for_bbox(139.5,35.4,139.9,35.8,1,2)
```

**`grid_lines_from_mesh(mesh_geojson)`** — Extract vertical/horizontal polylines for Scattermapbox.  
**`_norm(x: pd.Series) -> pd.Series`** (internal) — Clip to `[0,1]`.  

**`plot_probability_heatmap(mesh_geojson, probs_df, center_lat, center_lon, ..., min_prob, ...)`**  
Purpose: choropleth heatmap of per‑cell probabilities; supports grid outline & center marker.  
Notes: `probs_df` must include `['cell_id','prob']`; tune `min_prob` to hide noise.  
```python
from pbi.map_layers import plot_probability_heatmap
fig = plot_probability_heatmap(geojson, probs_df, 35.68, 139.76,
                               colorscale=color_scale_blue_purple(), min_prob=0.05)
```

---

### `pbi/geo_regions.py`

**`prefecture_selector()`**  
Purpose: prefecture dropdown (default Tokyo); drives bbox/mesh/heatmap sequence.  
```python
from pbi.geo_regions import prefecture_selector
pref = prefecture_selector()
```

**`hokkaido_split_selector(prefecture: str)`**  
Purpose: show sub‑region selector only when Hokkaidō is selected; otherwise return `None`.

---

### `pbi/ui_filters.py`

**`species_selector()`** — Species selector (bear/deer/boar; Japanese labels).  
**`_load_presence_override()`** (internal) — Load `data/species_presence.json` overrides.  
**`is_species_present(prefecture, hokkaido_part, species_jp) -> bool`** — Presence check with overrides.  
```python
from pbi.ui_filters import is_species_present
ok = is_species_present("北海道", "道東", "熊")
```
**`_load_bbox_override()`** (internal) — Load bbox overrides from `data/pref_bboxes.json`.  
**`get_pref_bbox(prefecture, hokkaido_part)`** — Return region bbox (prefer overrides).  
**`clamp_horizon(days) -> int`** — Enforce `[1,30]`.  
**`normalize_time_of_day(value) -> str`** — Normalize to `"午前"` or `"午後"` (absorbs AM/PM).

---

### `pbi/mock_data.py`

**`fetch_data(...) -> Optional[pd.DataFrame]`** — Placeholder for integrating your data source (currently unimplemented).  
**`model_predict(features) -> Optional[pd.Series]`** — Placeholder for model inference (currently unimplemented).  
**`_stable_seed(*parts) -> int`** (internal) — Deterministic seed via SHA‑256 over concatenated parts.  
**`_ids_hash(cell_ids) -> str`** (internal) — MD5 of `cell_id` column for cache keys.  
**`_rng_cached(n, seed, ids_hash) -> np.ndarray`** (internal) — Beta‑distributed pseudo‑probabilities `[0,1]` with LRU cache.  
**`synth_probabilities(cells_df, species, base_date, time_of_day, horizon_days, data_df=None) -> pd.DataFrame`** — Use existing `['cell_id','prob']`; else try `fetch_data`→`model_predict`, then synthesize deterministic pseudo‑probabilities.  
```python
from pbi.mock_data import synth_probabilities
probs = synth_probabilities(centers, "熊", "2025-01-01", "午前", 7)
```
