from __future__ import annotations
# === BEGIN: animal-risk-web-jp_full_bundle/pbi/pbi012_dummy_prob.py ===
# pbi/pbi012_dummy_prob.py

from typing import Optional
import hashlib
import numpy as np
import pandas as pd
from functools import lru_cache

def fetch_data(species: str, base_date: str, time_of_day: str, horizon_days: int) -> Optional[pd.DataFrame]:
    """
    外部データソースから特徴量を取得するためのプレースホルダです（未実装）。
    
    Args:
        species (str): 説明。
        base_date (str): 説明。
        time_of_day (str): 説明。
        horizon_days (int) -> Optional[pd.DataFrame]): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return None

def model_predict(features: pd.DataFrame) -> Optional[pd.Series]:
    """
    学習済みモデルで推論を実行するためのプレースホルダです（未実装）。
    
    Args:
        features (pd.DataFrame) -> Optional[pd.Series]): 説明。
    
    Returns:
        Any: 戻り値。
    """
    return None

def _stable_seed(*parts) -> int:
    """
    入力要素を連結して SHA-256 から決定的な乱数シードを導出します。
    
    Args:
    
    Returns:
        Any: 戻り値。
    """
    h = hashlib.sha256("::".join(map(str, parts)).encode("utf-8")).hexdigest()
    return int(h[:8], 16)

def _ids_hash(cell_ids: pd.Series) -> str:
    """
    セル ID 列から MD5 ハッシュを生成します（キャッシュキー向け）。
    
    Args:
        cell_ids (pd.Series) -> str): 説明。
    
    Returns:
        Any: 戻り値。
    """
    m = hashlib.md5()
    m.update(("|".join(map(str, cell_ids.tolist()))).encode("utf-8"))
    return m.hexdigest()

@lru_cache(maxsize=128)
def _rng_cached(n: int, seed: int, ids_hash: str) -> np.ndarray:
    """
    ベータ分布に基づく 0〜1 の擬似確率ベクトルを生成（LRU キャッシュ）。
    
    Args:
        n (int): 説明。
        seed (int): 説明。
        ids_hash (str) -> np.ndarray): 説明。
    
    Returns:
        Any: 戻り値。
    """
    rng = np.random.default_rng(seed)
    probs = rng.beta(1.2, 2.0, size=n)
    mask_zero = rng.random(n) < 0.05
    probs[mask_zero] = 0.0
    return probs

def synth_probabilities(
    cells_df: pd.DataFrame,
    species: str,
    base_date: str,
    time_of_day: str,
    horizon_days: int,
    data_df: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    """
    実データが無ければ決定的乱数で擬似確率を合成し、セル ID と結合します。
    
    Args:
        cells_df (pd.DataFrame): 説明。
        species (str): 説明。
        base_date (str): 説明。
        time_of_day (str): 説明。
        horizon_days (int): 説明。
        data_df (Optional[pd.DataFrame]): 説明。
        ) -> pd.DataFrame (Any): 説明。
    
    Returns:
        Any: 戻り値。
    """
    if data_df is not None and {"cell_id","prob"}.issubset(data_df.columns):
        out = data_df[["cell_id","prob"]].copy()
        out["prob"] = out["prob"].clip(0.0, 1.0)
        return out

    raw = fetch_data(species, base_date, time_of_day, horizon_days)
    if raw is not None:
        preds = model_predict(raw)
        if preds is not None and len(preds) == len(raw):
            return pd.DataFrame({"cell_id": raw["cell_id"].values, "prob": preds.clip(0.0,1.0)})

    seed = _stable_seed(species, base_date, time_of_day, horizon_days)
    ids_hash = _ids_hash(cells_df["cell_id"])
    probs = _rng_cached(len(cells_df), seed, ids_hash)
    return pd.DataFrame({"cell_id": cells_df["cell_id"].values, "prob": probs})

# === END: animal-risk-web-jp_full_bundle/pbi/pbi012_dummy_prob.py ===