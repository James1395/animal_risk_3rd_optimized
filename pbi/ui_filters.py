from __future__ import annotations
# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi006_species.py ===
"""
Integrated species module (all-lowercase pbi):
- species_selector(): 下拉選單（熊／鹿／猪）
- is_species_present(): 地域生息遮罩（鍵用日文物種）
- get_pref_bbox(): 各都道府縣（含北海道四分割）bbox 查詢，可用 data/pref_bboxes.json 覆蓋
"""

from typing import Tuple, Dict, Optional
import json
from pathlib import Path
import streamlit as st

def species_selector():
    """
    物種（熊／鹿／猪）の選択 UI を表示します。
    
    Args:
    
    Returns:
        Any: 戻り値。
    """
    return st.selectbox("動物種 / Species", ["熊","鹿","猪"], index=0)

# ---- 生息遮罩（預設，其他預設為 True；可被 JSON 覆蓋） ----
_DEFAULT_PRESENCE: Dict[tuple[str,str], bool] = {
    ("北海道", "猪"): False,
    ("北海道|道東", "猪"): False,
    ("北海道|道北", "猪"): False,
    ("北海道|道央", "猪"): False,
    ("北海道|道南", "猪"): False,
    ("沖縄県", "熊"): False,
    ("沖縄県", "鹿"): False,
}

def _load_presence_override() -> Dict[tuple[str,str], bool]:
    """
    `data/species_presence.json` を読み、生息可否の上書きを返します。
    
    Args:
        ) -> Dict[tuple[str,str], bool] (Any): 説明。
    
    Returns:
        Any: 戻り値。
    """
    p = Path("data/species_presence.json")
    if not p.exists():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: Dict[tuple[str,str], bool] = {}
    for region_key, mp in raw.items():
        if isinstance(mp, dict):
            for sp_jp, present in mp.items():
                out[(region_key, sp_jp)] = bool(present)
    return out

_OVR_PRES = _load_presence_override()

def is_species_present(prefecture: str, hokkaido_part: Optional[str], species_jp: str) -> bool:
    """
    地域（都道府県／北海道分区）における物種の生息可否を判定します。
    
    Args:
        prefecture (str): 説明。
        hokkaido_part (Optional[str]): 説明。
        species_jp (str) -> bool): 説明。
    
    Returns:
        Any: 戻り値。
    """
    key = prefecture if (prefecture != "北海道" or not hokkaido_part) else f"北海道|{hokkaido_part}"
    if (key, species_jp) in _OVR_PRES:
        return _OVR_PRES[(key, species_jp)]
    if (prefecture, species_jp) in _OVR_PRES:
        return _OVR_PRES[(prefecture, species_jp)]
    if (key, species_jp) in _DEFAULT_PRESENCE:
        return _DEFAULT_PRESENCE[(key, species_jp)]
    if (prefecture, species_jp) in _DEFAULT_PRESENCE:
        return _DEFAULT_PRESENCE[(prefecture, species_jp)]
    return True

# ---- BBox（內建為近似，建議以 data/pref_bboxes.json 覆蓋） ----
_BUILTIN_BBOX: Dict[str, Tuple[float,float,float,float]] = {
    "北海道": (139.0, 41.2, 147.7, 45.7),
    "北海道|道南": (139.0, 41.2, 143.0, 43.5),
    "北海道|道央": (140.5, 42.5, 143.5, 44.5),
    "北海道|道北": (141.0, 44.0, 145.0, 45.7),
    "北海道|道東": (142.5, 42.5, 147.7, 45.5),
    "青森県": (139.2, 40.2, 141.7, 41.6),
    "岩手県": (140.3, 38.7, 142.2, 40.5),
    "宮城県": (140.2, 37.8, 141.7, 38.9),
    "秋田県": (139.4, 39.2, 141.5, 40.7),
    "山形県": (139.5, 37.6, 140.6, 39.2),
    "福島県": (139.1, 36.7, 141.1, 37.9),
    "東京都": (139.4, 35.5, 139.95, 35.9),
    "神奈川県": (139.2, 35.2, 139.8, 35.6),
    "大阪府": (135.3, 34.3, 135.7, 34.8),
}

def _load_bbox_override() -> Dict[str, Tuple[float,float,float,float]]:
    """
    `data/pref_bboxes.json` を読み、地域キーの bbox 上書きを返します。
    
    Args:
        ) -> Dict[str, Tuple[float,float,float,float]] (Any): 説明。
    
    Returns:
        Any: 戻り値。
    """
    p = Path("data/pref_bboxes.json")
    if not p.exists():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: Dict[str, Tuple[float,float,float,float]] = {}
    for name, bbox in raw.items():
        if isinstance(bbox, (list, tuple)) and len(bbox) == 4:
            out[name] = tuple(map(float, bbox))
    return out

_OVR_BBOX = _load_bbox_override()

def get_pref_bbox(prefecture: str, hokkaido_part: Optional[str] = None) -> Tuple[float,float,float,float]:
    """
    地域（必要に応じて北海道分区）に対応する bbox を返します。
    
    Args:
        prefecture (str): 説明。
        hokkaido_part (Optional[str]): 説明。
    
    Returns:
        Any: 戻り値。
    """
    key = prefecture if not (prefecture == "北海道" and hokkaido_part) else f"北海道|{hokkaido_part}"
    if key in _OVR_BBOX:
        return _OVR_BBOX[key]
    if key in _BUILTIN_BBOX:
        return _BUILTIN_BBOX[key]
    if prefecture in _OVR_BBOX:
        return _OVR_BBOX[prefecture]
    if prefecture in _BUILTIN_BBOX:
        return _BUILTIN_BBOX[prefecture]
    return (128.0, 30.0, 146.0, 46.0)

# === END: animal-risk-web-jp_full_bundle/pbi/pbi006_species.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi009_horizon.py ===

def clamp_horizon(days: int) -> int:
    """
    予測ホライズン（日数）を 1〜30 の範囲に丸め込みます。
    
    Args:
        days (int) -> int): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return max(1, min(30, int(days)))

# === END: animal-risk-web-jp_full_bundle/pbi/pbi009_horizon.py ===

# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi010_time_toggle.py ===

def normalize_time_of_day(value: str) -> str:
    """
    時刻帯を正規化し、"午前" または "午後" を返します。
    
    Args:
        value (str) -> str): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return "午前" if value in ("午前","AM","am","morning") else "午後"

# === END: animal-risk-web-jp_full_bundle/pbi/pbi010_time_toggle.py ===