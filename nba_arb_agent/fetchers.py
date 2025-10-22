
import os
import time
import json
import requests
from dataclasses import dataclass
from typing import List

@dataclass
class Market:
    source: str
    game_id: str
    game_time_utc: str
    player_name: str
    team: str
    market_type: str
    line: float
    side: str
    retrieved_at: float

# ---------------- Helpers ----------------
def _map_stat(stat: str, mapping: dict) -> str:
    s = (stat or "").strip().lower()
    return mapping.get(s, (stat or "").upper())

# ---------------- PrizePicks ----------------
def fetch_prizepicks() -> List[Market]:
    pp_map = {
        "points":"PTS","pts":"PTS",
        "rebounds":"REB","rebs":"REB","reb":"REB",
        "assists":"AST","asts":"AST","ast":"AST",
        "pts+reb+ast":"PRA","pra":"PRA",
        "pts+reb":"P+R","points+rebounds":"P+R",
        "pts+ast":"PA","points+assists":"PA",
        "reb+ast":"A+R","rebounds+assists":"A+R",
    }
    url = os.getenv("PRIZEPICKS_PROJECTIONS_URL", "").strip() or "https://api.prizepicks.com/projections?league_id=7&per_page=500&single_stat=true"
    headers = {}
    if os.getenv("PRIZEPICKS_HEADERS"):
        try: headers = json.loads(os.getenv("PRIZEPICKS_HEADERS"))
        except: headers = {}
    now = time.time(); out: List[Market] = []
    try:
        r = requests.get(url, headers=headers, timeout=15); r.raise_for_status(); data = r.json()
    except Exception as e:
        print("PrizePicks fetch error:", e); return out

    data_list = data.get("data") if isinstance(data, dict) else (data if isinstance(data, list) else [])
    included = data.get("included", []) if isinstance(data, dict) else []
    player_by_id, team_by_player_id = {}, {}
    for inc in included:
        if inc.get("type") in ("players","player"):
            pid = str(inc.get("id")); attrs = inc.get("attributes",{})
            player_by_id[pid] = attrs.get("name") or attrs.get("display_name") or ""
            team_by_player_id[pid] = attrs.get("team") or attrs.get("team_abbr") or ""
    for proj in data_list:
        attrs = proj.get("attributes", {}); rel = proj.get("relationships", {})
        pid = str(rel.get("player", {}).get("data", {}).get("id", "")) if isinstance(rel.get("player"), dict) else ""
        if pid and pid in player_by_id:
            player_name = player_by_id[pid]; team = team_by_player_id.get(pid, "")
        else:
            player_name = attrs.get("player_name") or proj.get("player_name") or ""; team = ""
        stat_type = attrs.get("stat_type") or attrs.get("label") or attrs.get("stat") or ""
        market_type = _map_stat(stat_type, pp_map)
        line = attrs.get("value") or attrs.get("line_score") or attrs.get("line")
        try: line = float(line)
        except: line = None
        game_id = str(rel.get("game", {}).get("data", {}).get("id", "")) if isinstance(rel.get("game"), dict) else (attrs.get("game_id") or "")
        game_time_utc = attrs.get("start_time") or attrs.get("start_time_utc") or attrs.get("scheduled_at") or ""
        if player_name and market_type and line is not None:
            out.append(Market("PrizePicks", str(game_id), str(game_time_utc), player_name, team or "", market_type, float(line), "O", now))
    return out

# ---------------- Underdog ----------------
def fetch_underdog() -> List[Market]:
    ud_map = {
        "points":"PTS","pts":"PTS",
        "rebounds":"REB","reb":"REB","rebs":"REB",
        "assists":"AST","ast":"AST","asts":"AST",
        "points + rebounds + assists":"PRA","pra":"PRA","pts+reb+ast":"PRA",
        "points + rebounds":"P+R","pts+reb":"P+R",
        "points + assists":"PA","pts+ast":"PA",
        "rebounds + assists":"A+R","reb+ast":"A+R",
    }
    url = os.getenv("UNDERDOG_PROJECTIONS_URL", "").strip() or "https://api.underdogfantasy.com/beta/v1/over_under_lines"
    headers = {}
    if os.getenv("UNDERDOG_HEADERS"):
        try: headers = json.loads(os.getenv("UNDERDOG_HEADERS"))
        except: headers = {}
    now = time.time(); out: List[Market] = []
    try:
        r = requests.get(url, headers=headers, timeout=15); r.raise_for_status(); data = r.json()
    except Exception as e:
        print("Underdog fetch error:", e); return out
    items = []
    if isinstance(data, dict):
        for key in ["over_under_lines","data","props","projections","results"]:
            if isinstance(data.get(key), list): items = data[key]; break
    elif isinstance(data, list):
        items = data
    for it in items:
        player_name = it.get("player_name") or (it.get("player",{}).get("name") if isinstance(it.get("player"),dict) else "") or ""
        team = it.get("team") or (it.get("player",{}).get("team") if isinstance(it.get("player"),dict) else "") or ""
        stat = it.get("stat_type") or it.get("stat") or it.get("category") or it.get("display_stat") or ""
        market_type = _map_stat(stat, ud_map)
        line = it.get("line") or it.get("value") or it.get("line_score")
        try: line = float(line)
        except: line = None
        game_id = it.get("game_id") or (it.get("game",{}).get("id") if isinstance(it.get("game"),dict) else "")
        game_time_utc = it.get("start_time") or it.get("scheduled_at") or it.get("game_time") or ""
        if player_name and market_type and line is not None:
            out.append(Market("Underdog", str(game_id or ""), str(game_time_utc or ""), player_name, team, market_type, float(line), "O", now))
    return out

# ---------------- Pick6 ----------------
def fetch_pick6() -> List[Market]:
    p6_map = {
        "points":"PTS","pts":"PTS",
        "rebounds":"REB","reb":"REB",
        "assists":"AST","ast":"AST",
        "points + rebounds + assists":"PRA","pra":"PRA","pts+reb+ast":"PRA",
        "points + rebounds":"P+R","pts+reb":"P+R",
        "points + assists":"PA","pts+ast":"PA",
        "rebounds + assists":"A+R","reb+ast":"A+R",
    }
    url = os.getenv("PICK6_PROJECTIONS_URL", "").strip() or "https://api.pick6.com/v1/nba/projections"
    headers = {}
    if os.getenv("PICK6_HEADERS"):
        try: headers = json.loads(os.getenv("PICK6_HEADERS"))
        except: headers = {}
    now = time.time(); out: List[Market] = []
    try:
        r = requests.get(url, headers=headers, timeout=15); r.raise_for_status(); data = r.json()
    except Exception as e:
        print("Pick6 fetch error:", e); return out
    items = []
    if isinstance(data, dict):
        for key in ["data","projections","props","results"]:
            if isinstance(data.get(key), list): items = data[key]; break
    elif isinstance(data, list):
        items = data
    for it in items:
        player_name = it.get("player_name") or (it.get("player",{}).get("name") if isinstance(it.get("player"),dict) else "") or ""
        team = it.get("team") or (it.get("player",{}).get("team") if isinstance(it.get("player"),dict) else "") or ""
        stat = it.get("stat_type") or it.get("stat") or it.get("category") or ""
        market_type = _map_stat(stat, p6_map)
        line = it.get("line") or it.get("value") or it.get("line_score")
        try: line = float(line)
        except: line = None
        game_id = it.get("game_id") or (it.get("game",{}).get("id") if isinstance(it.get("game"),dict) else "")
        game_time_utc = it.get("start_time") or it.get("scheduled_at") or it.get("game_time") or ""
        if player_name and market_type and line is not None:
            out.append(Market("Pick6", str(game_id or ""), str(game_time_utc or ""), player_name, team, market_type, float(line), "O", now))
    return out

# ---------------- DFS Army ----------------
def fetch_dfsarmy() -> List[Market]:
    """Generic DFS Army props fetcher.
    Configure: DFSARMY_PROPS_URL and optional DFSARMY_HEADERS in .env.
    We attempt to parse common shapes and map 'stat'/'category' to markets.
    """
    dfs_map = {
        "points":"PTS","pts":"PTS",
        "rebounds":"REB","reb":"REB",
        "assists":"AST","ast":"AST",
        "points + rebounds + assists":"PRA","pra":"PRA","pts+reb+ast":"PRA",
        "points + rebounds":"P+R","pts+reb":"P+R",
        "points + assists":"PA","pts+ast":"PA",
        "rebounds + assists":"A+R","reb+ast":"A+R",
    }
    url = os.getenv("DFSARMY_PROPS_URL", "").strip()
    if not url:
        return []  # user must supply
    headers = {}
    if os.getenv("DFSARMY_HEADERS"):
        try: headers = json.loads(os.getenv("DFSARMY_HEADERS"))
        except: headers = {}
    now = time.time(); out: List[Market] = []
    try:
        r = requests.get(url, headers=headers, timeout=15); r.raise_for_status(); data = r.json()
    except Exception as e:
        print("DFS Army fetch error:", e); return out
    items = []
    if isinstance(data, dict):
        for key in ["data","projections","props","results","lines"]:
            if isinstance(data.get(key), list): items = data[key]; break
    elif isinstance(data, list):
        items = data
    for it in items:
        player_name = it.get("player_name") or (it.get("player",{}).get("name") if isinstance(it.get("player"),dict) else "") or ""
        team = it.get("team") or (it.get("player",{}).get("team") if isinstance(it.get("player"),dict) else "") or ""
        stat = it.get("stat_type") or it.get("stat") or it.get("category") or ""
        market_type = _map_stat(stat, dfs_map)
        line = it.get("line") or it.get("value") or it.get("line_score") or it.get("projection")
        try: line = float(line)
        except: line = None
        game_id = it.get("game_id") or (it.get("game",{}).get("id") if isinstance(it.get("game"),dict) else "")
        game_time_utc = it.get("start_time") or it.get("scheduled_at") or it.get("game_time") or ""
        if player_name and market_type and line is not None:
            out.append(Market("DFS Army", str(game_id or ""), str(game_time_utc or ""), player_name, team, market_type, float(line), "O", now))
    return out
