from __future__ import annotations
# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi004_prefecture.py ===
import streamlit as st
PREFS = ["北海道","青森県","岩手県","宮城県","秋田県","山形県","福島県","茨城県","栃木県","群馬県",
         "埼玉県","千葉県","東京都","神奈川県","新潟県","富山県","石川県","福井県","山梨県","長野県",
         "岐阜県","静岡県","愛知県","三重県","滋賀県","京都府","大阪府","兵庫県","奈良県","和歌山県",
         "鳥取県","島根県","岡山県","広島県","山口県","徳島県","香川県","愛媛県","高知県","福岡県",
         "佐賀県","長崎県","熊本県","大分県","宮崎県","鹿児島県","沖縄県"]
def prefecture_selector():
    """
    都道府県の選択 UI を表示します。
    
    Args:
    
    Returns:
        Any: 戻り値。
    """
    return st.selectbox("都道府県", options=PREFS, index=PREFS.index("東京都"))

# === END: animal-risk-web-jp_full_bundle/pbi/pbi004_prefecture.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi005_hokkaido.py ===

import streamlit as st
def hokkaido_split_selector(prefecture: str):
    """
    北海道の場合に分区（道南/道央/道北/道東）の選択 UI を表示します。
    
    Args:
        prefecture (str): 説明。
    
    Returns:
        Any: 戻り値。
    """
    if prefecture != "北海道":
        return None
    return st.selectbox("北海道の分区", ["道南","道央","道北","道東"], index=1)

# === END: animal-risk-web-jp_full_bundle/pbi/pbi005_hokkaido.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi007_center.py ===

from utils.geo import get_region_center, PREF_CENTERS
__all__ = ["get_region_center", "PREF_CENTERS"]

# === END: animal-risk-web-jp_full_bundle/pbi/pbi007_center.py ===