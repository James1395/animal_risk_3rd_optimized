# readme_jp.md

## プロジェクト概要（v12）
- **モジュール統合**：`pbi0xx.py` を 5 つの機能モジュールへ再編（`core_foundation.py`, `map_layers.py`, `geo_regions.py`, `ui_filters.py`, `mock_data.py`）。  
- **import の整理**：旧パス（`pbi.pbi0xx`）を廃止し、新しい統合モジュール名へ移行。  
- **ドキュメント整備**：すべての関数に **Google Style** 準拠の **日本語 docstrings** を付与（要点：用途・引数・戻り値・注意点）。  
- **互換性**：`from __future__ import annotations` を各ファイルの先頭に配置（構文エラー回避）。

## 実行方法
```bash
pip install -r requirements.txt
streamlit run app.py
```

## モジュール構成
- `pbi/core_foundation.py`：UI フレーム、基準日、カラースケール  
- `pbi/map_layers.py`：ベースマップ、メッシュ生成、確率ヒートマップ  
- `pbi/geo_regions.py`：都道府県／北海道分区の UI  
- `pbi/ui_filters.py`：物種・ホライズン・時刻帯 UI、地域関連ユーティリティ  
- `pbi/mock_data.py`：擬似確率の合成（安定乱数＋キャッシュ）

---

## 関数リファレンス（詳細）

### `pbi/core_foundation.py`

#### `render_frame(title: str)`
**何をするか**：ページ上部にタイトルを表示し、以降の UI を配置するための Streamlit コンテナを返します。  
**なぜ必要か**：ページの一貫した枠組み（タイトル・説明・操作領域）を提供し、実装者間で UI 置き場を揃えられます。  
**注意**：戻り値のコンテナを使って UI を追加すると、レイアウトが崩れにくくなります。  
**例**
```python
import streamlit as st
from pbi.core_foundation import render_frame
container = render_frame("獣害予測BIツール")
with container:
    st.write("ここに UI を配置します。")
```

#### `_today_jst() -> datetime.date` ＊内部向け
**何をするか**：JST（Asia/Tokyo）の現在日時から**日付のみ**を返します。  
**なぜ必要か**：基準日の初期値を日本時間で安定化。  
**注意**：タイムゾーンを前提とするため、他の TZ と混ぜないでください。

#### `list_base_dates(max_items: int) -> List[str]`
**何をするか**：今日を含め、過去に向けて `YYYY-MM-DD` 形式の基準日を `max_items` 件並べます。  
**なぜ必要か**：時系列の切替（当日/過去数日）の UI 選択肢にそのまま使えます。  
**例**
```python
from pbi.core_foundation import list_base_dates
dates = list_base_dates(7)  # 直近7日
```

#### `color_scale_blue_purple()`
**何をするか**：Plotly 用のブルー→パープルの連続カラースケールを返します。  
**なぜ必要か**：確率の強弱を直感的に表現（低：青、高：紫）。  
**注意**：0〜1 の値域を想定。範囲外は事前にクリップしてください。

---

### `pbi/map_layers.py`

#### `japan_basemap()`
**何をするか**：`carto-positron` ベースの日本全体マップ（余白 0）を返します。  
**なぜ必要か**：標準化された背景地図上に、メッシュやヒートマップを重ねられます。  
**例**
```python
import streamlit as st
from pbi.map_layers import japan_basemap
st.plotly_chart(japan_basemap(), use_container_width=True)
```

#### `_iter_cells(bounds_m: BoundsM, cell_size_m: float)` ＊内部向け
**何をするか**：メートル座標系の bbox を 1 辺 `cell_size_m` のグリッドに分割して逐次返します。  
**なぜ必要か**：1km メッシュなどの下敷き。  
**注意**：UTM などメートル系座標が前提。WGS84 度単位では使いません。

#### `_utm_crs_for_lon(lon: float) -> CRS` ＊内部向け
**何をするか**：経度から UTM ゾーン（北半球）を選び CRS を返す。  
**注意**：南半球は対象外。

#### `_make_transformers_for_bbox(min_lon, min_lat, max_lon, max_lat)` ＊内部向け
**何をするか**：WGS84（度）↔ UTM（m）の相互変換関数を生成。  
**なぜ必要か**：地理計算をメートル単位で安定させるため。

#### `_mesh_core_cached(min_lon, min_lat, max_lon, max_lat, km_step, padding_km)` ＊内部向け
**何をするか**：bbox・解像度・パディングからメッシュと中心点を構築（LRU キャッシュ）。  
**注意**：入力が同じなら高速に再利用されます。

#### `make_mesh_for_bbox(min_lon, min_lat, max_lon, max_lat, km_step, padding_km)`
**何をするか**：1km 相当のメッシュ GeoJSON と各セル中心点の DataFrame を返します。  
**なぜ必要か**：確率や指標をセル単位で可視化するための最小単位を統一。  
**例**
```python
from pbi.map_layers import make_mesh_for_bbox
geojson, centers = make_mesh_for_bbox(139.5, 35.4, 139.9, 35.8, km_step=1, padding_km=2)
```

#### `grid_lines_from_mesh(mesh_geojson: dict)`
**何をするか**：メッシュの縦横ライン座標を抽出（Scattermapbox で線描画に使用）。  
**注意**：描画負荷を考慮し、線幅・数を調整。

#### `_norm(x: pd.Series) -> pd.Series` ＊内部向け
**何をするか**：値を `[0,1]` にクリップ。  
**注意**：前処理の最終段で使用。

#### `plot_probability_heatmap(...)`
**何をするか**：セル別の出現確率を Choroplethmapbox で描画（中心点や格子線の重畳に対応）。  
**なぜ必要か**：空間的な高リスク領域を直感的に把握。  
**注意**：`probs_df` は `['cell_id','prob']` 必須。`min_prob` で弱信号を間引き可能。  
**例（最小）**
```python
from pbi.map_layers import plot_probability_heatmap
fig = plot_probability_heatmap(geojson, probs_df, center_lat=35.68, center_lon=139.76,
                              colorscale=color_scale_blue_purple(), min_prob=0.05,
                              show_grid_outline=True, grid_outline_width=0.5)
```

---

### `pbi/geo_regions.py`

#### `prefecture_selector()`
**何をするか**：都道府県の選択 UI を表示（既定：東京都）。  
**なぜ必要か**：地域を選んでから bbox・メッシュ・ヒートマップを生成する導線に。  
**例**
```python
import streamlit as st
from pbi.geo_regions import prefecture_selector
pref = prefecture_selector()
st.write("選択:", pref)
```

#### `hokkaido_split_selector(prefecture: str)`
**何をするか**：選択が北海道のときだけ、道南/道央/道北/道東の分区 UI を出す。  
**注意**：北海道以外では `None` を返却。  
**例**
```python
from pbi.geo_regions import hokkaido_split_selector
part = hokkaido_split_selector(pref)
```

---

### `pbi/ui_filters.py`

#### `species_selector()`
**何をするか**：物種（熊／鹿／猪）選択 UI。  
**なぜ必要か**：生息可否やモデル入力に反映。  

#### `_load_presence_override() -> dict[(str,str), bool]` ＊内部向け
**何をするか**：`data/species_presence.json` を読み、生息可否の上書きを読み込む。  
**注意**：ファイルが無い場合は空辞書。

#### `is_species_present(prefecture, hokkaido_part, species_jp) -> bool`
**何をするか**：地域×物種の生息有無を判定（上書きを優先、無ければ既定）。  
**例**
```python
from pbi.ui_filters import is_species_present
ok = is_species_present("北海道", "道東", "熊")
```

#### `_load_bbox_override() -> dict[str, tuple[float,float,float,float]]` ＊内部向け
**何をするか**：`data/pref_bboxes.json` の上書き bbox を読み込む。

#### `get_pref_bbox(prefecture, hokkaido_part)`
**何をするか**：地域の bbox を返す（上書き > 既定）。  
**例**
```python
from pbi.ui_filters import get_pref_bbox
min_lon, min_lat, max_lon, max_lat = get_pref_bbox(pref, part)
```

#### `clamp_horizon(days: int) -> int`
**何をするか**：ホライズン（日数）を `[1, 30]` に丸め込む。  
**注意**：UI 入力のバリデーションに利用。

#### `normalize_time_of_day(value: str) -> str`
**何をするか**：時刻帯表現を正規化し、`午前` / `午後` を返す。  
**注意**：英字（AM/PM）や別表記を吸収。

---

### `pbi/mock_data.py`

#### `fetch_data(species, base_date, time_of_day, horizon_days) -> Optional[pd.DataFrame]`
**何をするか**：実運用の外部データ取り込み口（現状は未実装プレースホルダ）。  
**なぜ必要か**：後で本番データ源に差し替えるための拡張点。  
**注意**：未実装のため `None` を返す実装を想定。

#### `model_predict(features: pd.DataFrame) -> Optional[pd.Series]`
**何をするか**：学習済みモデルによる推論（未実装プレースホルダ）。  
**注意**：本番モデルを組み込むまで `None` を返す。

#### `_stable_seed(*parts) -> int` ＊内部向け
**何をするか**：入力要素の連結を SHA-256 し、決定的な乱数シードを得る。  
**なぜ必要か**：擬似確率の再現性を担保。

#### `_ids_hash(cell_ids: pd.Series) -> str` ＊内部向け
**何をするか**：`cell_id` から MD5 を生成（キャッシュキー）。

#### `_rng_cached(n, seed, ids_hash) -> np.ndarray` ＊内部向け
**何をするか**：ベータ分布に基づく `[0,1]` の擬似確率を生成（LRU キャッシュ）。  
**注意**：希少領域を表現するために 0 を混入。

#### `synth_probabilities(cells_df, species, base_date, time_of_day, horizon_days, data_df=None) -> pd.DataFrame`
**何をするか**：既存 `['cell_id','prob']` があれば使用。無ければ `fetch_data`→`model_predict`、最後に決定的乱数で合成。  
**例（最小）**
```python
from pbi.mock_data import synth_probabilities
probs = synth_probabilities(centers, "熊", "2025-01-01", "午前", 7, data_df=None)
```
