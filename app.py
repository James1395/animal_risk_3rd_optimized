# app.py — latest, all-lowercase pbi imports, full-prefecture coverage & transparent-0 colors
import streamlit as st

# selectors
from pbi.geo_regions import prefecture_selector
from pbi.geo_regions import hokkaido_split_selector
from pbi.ui_filters import species_selector, get_pref_bbox, is_species_present  # species-integrated module

# core features
from pbi.core_foundation import render_frame
from pbi.map_layers import japan_basemap
from pbi.geo_regions import get_region_center
from pbi.core_foundation import list_base_dates
from pbi.ui_filters import clamp_horizon
from pbi.ui_filters import normalize_time_of_day
from pbi.map_layers import make_mesh_for_bbox
from pbi.mock_data import synth_probabilities
from pbi.map_layers import plot_probability_heatmap
from pbi.core_foundation import color_scale_blue_purple

st.set_page_config(page_title="獣害予測BIツール", layout="wide")

with st.sidebar:
    st.title("設定 / Settings")
    st.caption("地域・動物の選択 / Region & Species")
    prefecture = prefecture_selector()
    hokkaido_part = hokkaido_split_selector(prefecture)
    species = species_selector()  # "熊" / "鹿" / "猪"

    st.caption("予測条件 / Prediction")
    base_date = st.selectbox("基準日 / Base date", list_base_dates(30), index=0)  # JST: today/yesterday/day before
    horizon_days = clamp_horizon(st.slider("予測日数 / Forecast days", 1, 30, 7))
    time_of_day = normalize_time_of_day(st.radio("時間帯 / Time of day", ["午前","午後"], index=0, horizontal=True))

    st.caption("表示の調整 / Display")
    grid_opacity = st.slider("網格透明度 / Grid opacity", 0.10, 1.00, 1.00, 0.05)  # keep 1.0; per-cell alpha via colorscale
    show_outline = st.checkbox("顯示格線外框 / Show grid outlines", value=False)
    outline_width = st.slider("外框線粗細 / Outline width", 0.0, 1.5, 0.0, 0.1)
    min_prob = st.slider("最小機率閾值 / Min probability", 0.0, 1.0, 0.0, 0.05)

container = render_frame(title="獣害予測BIツール")

with container:
    # map center for marker/zoom
    center_lat, center_lon = get_region_center(prefecture, hokkaido_part)

    # build 1km grid fully covering the selected prefecture (supports Hokkaido splits)
    min_lon, min_lat, max_lon, max_lat = get_pref_bbox(prefecture, hokkaido_part)
    mesh_geojson, cells_df = make_mesh_for_bbox(min_lon, min_lat, max_lon, max_lat, km_step=1, padding_km=2.0)

    # presence masking by region/species
    present = is_species_present(prefecture, hokkaido_part, species)
    if not present:
        import pandas as pd
        probs_df = pd.DataFrame({"cell_id": [], "prob": []})
    else:
        probs_df = synth_probabilities(
            cells_df,
            species=species,           # Japanese labels propagated through the pipeline
            base_date=base_date,
            time_of_day=time_of_day,
            horizon_days=horizon_days,
        )

    # heatmap with 0 → transparent, blue → purple ramp
    fig = plot_probability_heatmap(
        mesh_geojson, probs_df, center_lat, center_lon,
        colorscale=color_scale_blue_purple(),
        opacity=grid_opacity,
        show_grid_outline=show_outline,
        grid_outline_width=outline_width,
        min_prob=min_prob,
        center_label=prefecture if prefecture != "北海道" else f"北海道（{hokkaido_part}）"
    )
    st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

with st.expander("現在の選択内容 / Current selections"):
    st.write({
        "prefecture": prefecture, "hokkaido_split": hokkaido_part, "species": species,
        "base_date": base_date, "horizon_days": horizon_days, "time_of_day": time_of_day,
        "grid_opacity": grid_opacity, "show_outline": show_outline, "outline_width": outline_width,
        "min_prob": min_prob
    })