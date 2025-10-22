
import os, time, threading
from flask import Flask, render_template, jsonify, request
from fetchers import fetch_prizepicks, fetch_underdog, fetch_pick6, fetch_dfsarmy
from normalizer import to_rows, canonical_key
from matcher import group_by_key, compute_discrepancies
from settings import POLL_INTERVAL, BANDS_GLOBAL, PER_MARKET_BANDS, ENABLE_PRIZEPICKS, ENABLE_UNDERDOG, ENABLE_PICK6, ENABLE_DFSARMY
from db import init_db, insert_batch, get_history
from alerts import maybe_alert, stake_suggestion

app = Flask(__name__)
init_db()

CACHE = {
    "last_update_epoch": 0,
    "rows": [],
    "discrepancies": []
}

def color_for_pct(pct: float, market: str):
    bands = PER_MARKET_BANDS.get(market.upper(), BANDS_GLOBAL)
    abs_pct = abs(pct)
    for lo, hi, color in bands:
        if lo <= abs_pct < hi:
            return color
    return "#ffffff"

def poller():
    while True:
        try:
            rows = []
            if ENABLE_PRIZEPICKS: rows += to_rows(fetch_prizepicks())
            if ENABLE_UNDERDOG:   rows += to_rows(fetch_underdog())
            if ENABLE_PICK6:      rows += to_rows(fetch_pick6())
            if ENABLE_DFSARMY:    rows += to_rows(fetch_dfsarmy())

            groups = group_by_key(rows, canonical_key)
            discrepancies = compute_discrepancies(groups)

            now_ts = int(time.time())
            for d in discrepancies:
                d["row_color"] = color_for_pct(d.get("pct_diff", 0.0), d.get("market_type",""))
                if d.get("flagged"):
                    maybe_alert(d)
                # staking preview for UI
                mode, amt, note = stake_suggestion(abs(d.get("pct_diff", 0.0)))
                d["stake_mode"] = mode
                d["stake_amount"] = amt
                d["stake_note"] = note
                d["ts"] = now_ts

            CACHE["last_update_epoch"] = now_ts
            CACHE["rows"] = rows
            CACHE["discrepancies"] = discrepancies
            insert_batch(discrepancies)

        except Exception as e:
            print("Poller error:", e)
        time.sleep(POLL_INTERVAL)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/discrepancies")
def api_discrepancies():
    # optional filters: player, team, market, source
    player = request.args.get("player","").strip().lower()
    team = request.args.get("team","").strip().lower()
    market = request.args.get("market","").strip().upper()
    source = request.args.get("source","").strip().lower()

    data = CACHE["discrepancies"]
    def ok(row):
        if player and player not in row["player_name"].lower(): return False
        if team and team != (row.get("team","") or "").lower(): return False
        if market and market != row.get("market_type","").upper(): return False
        if source and source != row.get("source","").lower(): return False
        return True

    filtered = [r for r in data if ok(r)]
    return jsonify({
        "last_update_epoch": CACHE["last_update_epoch"],
        "discrepancies": filtered
    })

@app.route("/api/history")
def api_history():
    player = request.args.get("player","").strip()
    market = request.args.get("market","").strip()
    limit = int(request.args.get("limit","200"))
    if not player or not market:
        return jsonify({"error":"player and market required"}), 400
    rows = get_history(player, market, limit)
    out = [{"ts": r[0], "source": r[1], "line": r[2], "median": r[3], "pct_diff": r[4]} for r in rows][::-1]
    return jsonify(out)

if __name__ == "__main__":
    t = threading.Thread(target=poller, daemon=True)
    t.start()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")), debug=True)
