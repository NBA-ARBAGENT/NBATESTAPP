
import sqlite3
from typing import List, Dict, Any, Tuple
from settings import DB_PATH, MAX_HISTORY_ROWS

DDL = """
CREATE TABLE IF NOT EXISTS snapshots (
  ts INTEGER NOT NULL,
  player TEXT NOT NULL,
  market TEXT NOT NULL,
  game_time_utc TEXT,
  source TEXT NOT NULL,
  line REAL,
  median_line REAL,
  pct_diff REAL,
  flagged INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_snapshots_key ON snapshots (player, market, source, ts);
CREATE INDEX IF NOT EXISTS ix_snapshots_flag ON snapshots (flagged, ts);
"""

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as con:
        con.executescript(DDL)

def insert_batch(rows: List[Dict[str, Any]]):
    if not rows: return
    with get_conn() as con:
        con.executemany(
            "INSERT INTO snapshots (ts, player, market, game_time_utc, source, line, median_line, pct_diff, flagged) VALUES (?,?,?,?,?,?,?,?,?)",
            [
                (r.get("ts"), r["player_name"], r["market_type"], r.get("game_time_utc",""), r["source"],
                 float(r["line"]), float(r["median_line"]), float(r["pct_diff"]), 1 if r.get("flagged") else 0)
                for r in rows
            ]
        )
        # Soft prune to cap DB size
        con.execute("DELETE FROM snapshots WHERE rowid IN (SELECT rowid FROM snapshots ORDER BY ts ASC LIMIT (SELECT MAX(0, COUNT(*)-? ) FROM snapshots))", (MAX_HISTORY_ROWS,))

def get_history(player: str, market: str, limit:int=200) -> List[Tuple]:
    with get_conn() as con:
        cur = con.execute(
            "SELECT ts, source, line, median_line, pct_diff FROM snapshots WHERE player=? AND market=? ORDER BY ts DESC LIMIT ?",
            (player, market, limit)
        )
        return cur.fetchall()
