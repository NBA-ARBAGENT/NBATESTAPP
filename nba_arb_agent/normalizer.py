
from typing import List, Dict, Tuple
from dataclasses import asdict
from fetchers import Market

def to_rows(markets: List[Market]) -> List[Dict]:
    return [asdict(m) for m in markets]

def canonical_key(row: Dict) -> Tuple[str, str, str]:
    return (row["player_name"].strip().title(), row["market_type"].upper(), row["game_time_utc"])
