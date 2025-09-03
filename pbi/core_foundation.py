from __future__ import annotations
# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi002_base.py ===

import streamlit as st
def render_frame(title: str = "獣害予測BIツール"):
    """
    ページタイトルを表示し、以降の UI 要素を配置するためのコンテナを返します。
    
    Args:
        title (str): 説明。
    
    Returns:
        Any: 戻り値。
    """
    st.title(title)
    return st.container()

# === END: animal-risk-web-jp_full_bundle/pbi/pbi002_base.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi008_base_date.py ===

import datetime as dt
from zoneinfo import ZoneInfo
from typing import List
JST = ZoneInfo("Asia/Tokyo")
def _today_jst() -> dt.date:
    """
    JST（Asia/Tokyo）の現在日時から日付のみを返します。
    
    Args:
        ) -> dt.date (Any): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return dt.datetime.now(JST).date()
def list_base_dates(max_items: int = 3) -> List[str]:
    """
    今日から過去に向けて `max_items` 件の基準日（YYYY-MM-DD）を列挙します。
    
    Args:
        max_items (int): 説明。
    
    Returns:
        Any: 戻り値。
    """
    n = 3
    today = _today_jst()
    return [(today - dt.timedelta(days=i)).isoformat() for i in range(n)]

# === END: animal-risk-web-jp_full_bundle/pbi/pbi008_base_date.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi014_colors.py ===
def color_scale_blue_purple():
    """
    Plotly 用のブルー→パープル連続カラースケールを返します。
    
    Args:
    
    Returns:
        Any: 戻り値。
    """
    return [
        [0.00, "rgba(0, 0, 0, 0.0)"],
        [0.01, "rgba(0, 102, 255, 0.35)"],
        [0.25, "rgba(0, 92, 230, 0.55)"],
        [0.50, "rgba(0, 72, 200, 0.75)"],
        [0.75, "rgba(80, 40, 200, 0.9)"],
        [1.00, "rgba(128, 0, 200, 1.0)"],
    ]

# === END: animal-risk-web-jp_full_bundle/pbi/pbi014_colors.py ===