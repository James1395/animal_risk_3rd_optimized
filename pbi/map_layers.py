from __future__ import annotations
# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi003_map.py ===

import plotly.express as px
import pandas as pd
def japan_basemap():
    """
    日本全体のベースマップ（carto-positron, 余白 0）を生成します。
    
    Args:
    
    Returns:
        Any: 戻り値。
    """
    df = pd.DataFrame(dict(lat=[36.2048], lon=[138.2529]))
    fig = px.scatter_mapbox(df, lat="lat", lon="lon", zoom=3.7, height=500)
    fig.update_layout(mapbox_style="carto-positron", margin={"l":0,"r":0,"t":0,"b":0})
    return fig

# === END: animal-risk-web-jp_full_bundle/pbi/pbi003_map.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi011_mesh.py ===
# pbi/pbi011_mesh.py

from dataclasses import dataclass
from typing import Tuple, List, Dict, Any, Optional
import math
from functools import lru_cache

from shapely.geometry import box, Polygon
from shapely.ops import transform as shp_transform
from pyproj import CRS, Transformer
import pandas as pd

@dataclass(frozen=True)
class BoundsM:
    min_x: float; min_y: float; max_x: float; max_y: float

def _iter_cells(bounds_m: BoundsM, cell_size_m: float):
    """
    メートル座標系の bbox とセルサイズから格子セルを逐次生成します。
    
    Args:
        bounds_m (BoundsM): 説明。
        cell_size_m (float): 説明。
    
    Returns:
        Any: 戻り値。
    """
    nx = max(1, math.ceil((bounds_m.max_x - bounds_m.min_x) / cell_size_m))
    ny = max(1, math.ceil((bounds_m.max_y - bounds_m.min_y) / cell_size_m))
    for ix in range(nx):
        x0 = bounds_m.min_x + ix * cell_size_m
        x1 = min(x0 + cell_size_m, bounds_m.max_x)
        for iy in range(ny):
            y0 = bounds_m.min_y + iy * cell_size_m
            y1 = min(y0 + cell_size_m, bounds_m.max_y)
            yield ix, iy, box(x0, y0, x1, y1)

# --------- Local UTM selection (precise 1km cells) ---------
def _utm_crs_for_lon(lon: float) -> CRS:
    """
    経度に応じた UTM ゾーン（北半球）の CRS を返します。
    
    Args:
        lon (float) -> CRS): 説明。
    
    Returns:
        Any: 戻り値。
    """
    zone = int((lon + 180) // 6) + 1
    return CRS.from_epsg(32600 + zone)  # WGS84 / UTM N

def _make_transformers_for_bbox(min_lon: float, min_lat: float, max_lon: float, max_lat: float):
    """
    EPSG:4326 とローカル UTM の相互変換関数を bbox に基づいて構築します。
    
    Args:
        min_lon (float): 説明。
        min_lat (float): 説明。
        max_lon (float): 説明。
        max_lat (float): 説明。
    
    Returns:
        Any: 戻り値。
    """
    cx = (min_lon + max_lon) / 2.0
    crs_utm = _utm_crs_for_lon(cx)
    to_m = Transformer.from_crs("EPSG:4326", crs_utm, always_xy=True).transform
    to_deg = Transformer.from_crs(crs_utm, "EPSG:4326", always_xy=True).transform
    return to_m, to_deg

@lru_cache(maxsize=64)
def _mesh_core_cached(min_lon: float, min_lat: float, max_lon: float, max_lat: float,
                      km_step: float, padding_km: float):
    """
    bbox と解像度からメッシュ Feature 群とセル中心点一覧を構築（キャッシュ）します。
    
    Args:
        min_lon (float): 説明。
        min_lat (float): 説明。
        max_lon (float): 説明。
        max_lat (float): 説明。
        km_step (float): 説明。
        padding_km (float): 説明。
    
    Returns:
        Any: 戻り値。
    """
    to_m, to_deg = _make_transformers_for_bbox(min_lon, min_lat, max_lon, max_lat)
    x0, y0 = to_m(min_lon, min_lat); x1, y1 = to_m(max_lon, max_lat)
    min_x, max_x = (x0, x1) if x0 <= x1 else (x1, x0)
    min_y, max_y = (y0, y1) if y0 <= y1 else (y1, y0)

    pad = float(padding_km) * 1000.0
    b = BoundsM(min_x - pad, min_y - pad, max_x + pad, max_y + pad)
    cell_size_m = float(km_step) * 1000.0

    features: List[Dict[str, Any]] = []
    centers: List[Dict[str, Any]] = []

    for ix, iy, cell_m in _iter_cells(b, cell_size_m):
        cell_ll = shp_transform(to_deg, cell_m)  # back to WGS84 for plotting
        c = cell_ll.centroid
        lat_c, lon_c = float(c.y), float(c.x)
        cell_id = f"r{iy}c{ix}"
        xs, ys = cell_ll.exterior.coords.xy
        ring = [[float(xs[0]), float(ys[0])],
                [float(xs[1]), float(ys[1])],
                [float(xs[2]), float(ys[2])],
                [float(xs[3]), float(ys[3])],
                [float(xs[0]), float(ys[0])]]
        features.append({
            "type": "Feature",
            "properties": {"id": cell_id},
            "geometry": {"type": "Polygon", "coordinates": [ring]},
        })
        centers.append((cell_id, int(iy), int(ix), lat_c, lon_c))

    return features, centers

def make_mesh_for_bbox(min_lon: float, min_lat: float, max_lon: float, max_lat: float,
                       km_step: int = 1, padding_km: float = 2.0):
    """
    緯度経度の bbox からメッシュ GeoJSON とセル中心 DataFrame を生成します。
    
    Args:
        min_lon (float): 説明。
        min_lat (float): 説明。
        max_lon (float): 説明。
        max_lat (float): 説明。
        km_step (int): 説明。
        padding_km (float): 説明。
    
    Returns:
        Any: 戻り値。
    """
    features, centers = _mesh_core_cached(
        round(min_lon, 5), round(min_lat, 5), round(max_lon, 5), round(max_lat, 5),
        float(km_step), float(padding_km)
    )
    mesh_geojson = {"type": "FeatureCollection", "features": features}
    cells_df = pd.DataFrame(centers, columns=["cell_id","row","col","lat","lon"])
    return mesh_geojson, cells_df

def grid_lines_from_mesh(mesh_geojson: dict):
    """
    メッシュ GeoJSON から縦横の格子線座標を抽出します。
    
    Args:
        mesh_geojson (dict): 説明。
    
    Returns:
        Any: 戻り値。
    """
    xs = set(); ys = set()
    for f in mesh_geojson["features"]:
        ring = f["geometry"]["coordinates"][0]
        xs.update([ring[0][0], ring[1][0], ring[2][0], ring[3][0]])
        ys.update([ring[0][1], ring[1][1], ring[2][1], ring[3][1]])
    xs = sorted(xs); ys = sorted(ys)
    miny, maxy = ys[0], ys[-1]
    minx, maxx = xs[0], xs[-1]

    v_lon, v_lat = [], []
    for x in xs:
        v_lon.extend([x, x, None]); v_lat.extend([miny, maxy, None])

    h_lon, h_lat = [], []
    for y in ys:
        h_lon.extend([minx, maxx, None]); h_lat.extend([y, y, None])

    return (v_lon, v_lat), (h_lon, h_lat)

# === END: animal-risk-web-jp_full_bundle/pbi/pbi011_mesh.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi013_heatmap.py ===
# pbi/pbi013_heatmap.py

import numpy as np
import pandas as pd
import plotly.graph_objects as go

def _norm(x: pd.Series) -> pd.Series:
    """
    確率（スコア）列を 0〜1 にクリップします。
    
    Args:
        x (pd.Series) -> pd.Series): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return x.clip(lower=0.0, upper=1.0)

def plot_probability_heatmap(
    mesh_geojson: dict,
    probs_df: pd.DataFrame,
    center_lat: float,
    center_lon: float,
    colorscale,
    opacity: float = 1.0,
    show_grid_outline: bool = False,
    grid_outline_width: float = 0.0,
    min_prob: float = 0.0,
    center_label: str = "center",
):
    """
    セル別の出現確率を Choroplethmapbox で可視化します。
    
    Args:
        mesh_geojson (dict): 説明。
        probs_df (pd.DataFrame): 説明。
        center_lat (float): 説明。
        center_lon (float): 説明。
        colorscale (Any): 説明。
        opacity (float): 説明。
        show_grid_outline (bool): 説明。
        grid_outline_width (float): 説明。
        min_prob (float): 説明。
        center_label (str): 説明。
    
    Returns:
        Any: 戻り値。
    """
    probs_df = probs_df.copy()
    if "prob" not in probs_df.columns:
        raise ValueError("probs_df must contain a 'prob' column in [0,1].")
    probs_df["prob"] = _norm(probs_df["prob"])
    if min_prob > 0.0:
        probs_df = probs_df.loc[probs_df["prob"] >= float(min_prob)]

    id_to_prob = dict(zip(probs_df["cell_id"], probs_df["prob"]))
    feature_ids = [f["properties"]["id"] for f in mesh_geojson["features"]]
    z = np.fromiter((id_to_prob.get(fid, np.nan) for fid in feature_ids), dtype=float, count=len(feature_ids))

    fig = go.Figure()
    fig.add_trace(go.Choroplethmapbox(
        geojson=mesh_geojson,
        featureidkey="properties.id",
        locations=feature_ids,
        z=z,
        colorscale=colorscale,
        zmin=0.0, zmax=1.0,
        marker=dict(line=dict(width=0)),
        showscale=True,
        hoverinfo="skip",
        name="Probability",
        marker_opacity=float(opacity),
    ))

    if show_grid_outline and grid_outline_width > 0.0:
        try:
            from pbi.pbi011_mesh import grid_lines_from_mesh
            (v_lon, v_lat), (h_lon, h_lat) = grid_lines_from_mesh(mesh_geojson)
            fig.add_trace(go.Scattermapbox(
                lon=v_lon, lat=v_lat, mode="lines",
                line=dict(width=float(grid_outline_width), color="rgba(0,0,0,0.25)"),
                name="Grid V", hoverinfo="skip", showlegend=False,
            ))
            fig.add_trace(go.Scattermapbox(
                lon=h_lon, lat=h_lat, mode="lines",
                line=dict(width=float(grid_outline_width), color="rgba(0,0,0,0.25)"),
                name="Grid H", hoverinfo="skip", showlegend=False,
            ))
        except Exception:
            pass

    fig.add_trace(go.Scattermapbox(
        lon=[center_lon], lat=[center_lat],
        mode="markers+text",
        marker=dict(size=10),
        text=[center_label],
        textposition="top center",
        name="Center"
    ))

    fig.update_layout(
        mapbox_style="open-street-map",
        mapbox=dict(center=dict(lat=center_lat, lon=center_lon), zoom=6),
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.01),
    )
    return fig

# === END: animal-risk-web-jp_full_bundle/pbi/pbi013_heatmap.py ===