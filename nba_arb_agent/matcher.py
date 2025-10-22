
from typing import Dict
import statistics
from settings import THRESHOLDS, DEFAULT_THRESHOLD

def group_by_key(rows, key_fn):
    groups = {}
    for r in rows:
        k = key_fn(r)
        groups.setdefault(k, []).append(r)
    return groups

def _thr_for(market: str) -> float:
    return THRESHOLDS.get(market.upper(), DEFAULT_THRESHOLD)

def compute_discrepancies(groups: Dict):
    results = []
    for key, items in groups.items():
        lines = [i.get("line") for i in items if i.get("line") is not None]
        if not lines:
            continue
        median_line = statistics.median(lines)
        market = items[0].get("market_type","")
        thr = _thr_for(market)
        for i in items:
            pct_diff = 0.0 if median_line == 0 else (i["line"] - median_line) / median_line * 100.0
            i_out = dict(i)
            i_out["median_line"] = round(median_line, 2)
            i_out["pct_diff"] = round(pct_diff, 2)
            i_out["flagged"] = abs(pct_diff) >= thr
            i_out["threshold_used"] = thr
            results.append(i_out)
    return results
