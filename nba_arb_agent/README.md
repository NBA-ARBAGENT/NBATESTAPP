
# NBA Props Discrepancy Agent — Full Upgrade
Sources: PrizePicks · Underdog · Pick6 · DFS Army

**Features**
- Player-prop lines normalized across sources
- Per-market thresholds and optional per-market color bands
- 1-minute polling (configurable)
- Red→Green color coding by absolute % discrepancy vs median
- SQLite history + sparkline chart (click "view")
- Slack, Telegram, **Email** alerts with cooldown
- Auto-stake suggestions (fixed units or Kelly-style approx)
- Filters: player, team, market, source
- Dockerfile included

## Configure `.env`
```
PORT=8080
POLL_INTERVAL=60
TIMEZONE=America/Chicago

# Thresholds
THR_PTS=5
THR_REB=6
THR_AST=7
THR_PRA=5
THR_PR=6
THR_PA=6
THR_ARBAL=6
THR_DEFAULT=6

# Optional per-market color bands (JSON)
# PER_MARKET_BANDS={"PTS":[[0,3,"#f8d7da"],[3,5,"#fff3cd"],[5,8,"#d4edda"],[8,1000,"#c3e6cb"]]}

# Alerts
ENABLE_ALERTS=false
ALERT_COOLDOWN_SEC=900
SLACK_WEBHOOK_URL=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

# Email alerts
ENABLE_EMAIL_ALERTS=false
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=you@gmail.com
SMTP_PASS=your_app_password
SMTP_FROM=you@gmail.com
SMTP_TO=you@yourdomain.com,teammate@yourdomain.com

# Staking
STAKING_MODE=fixed   # 'fixed' or 'kelly'
BANKROLL=1000
UNIT_SIZE=25
PAYOUT_MULTIPLE=1.0
EDGE_PER_PCT_DIFF=0.003
MAX_KELLY_FRACTION=0.05

# Provider endpoints/headers (update from Network tab if defaults fail)
PRIZEPICKS_PROJECTIONS_URL=https://api.prizepicks.com/projections?league_id=7&per_page=500&single_stat=true
PRIZEPICKS_HEADERS={"User-Agent":"Mozilla/5.0","Accept":"application/json"}

UNDERDOG_PROJECTIONS_URL=https://api.underdogfantasy.com/beta/v1/over_under_lines
UNDERDOG_HEADERS={"User-Agent":"Mozilla/5.0","Accept":"application/json"}

PICK6_PROJECTIONS_URL=https://api.pick6.com/v1/nba/projections
PICK6_HEADERS={"User-Agent":"Mozilla/5.0","Accept":"application/json"}

# DFS Army (you must supply; check your DFS Army tools or API)
DFSARMY_PROPS_URL=
DFSARMY_HEADERS={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
```

## Run locally
```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:8080

## Docker
```
docker build -t nba-arb-agent .
docker run -p 8080:8080 --env-file .env nba-arb-agent
```

## Notes
- Respect each provider’s Terms of Service and applicable law (Wisconsin).
- Kelly staking is an approximation; use conservative parameters.
- If any endpoint changes, copy the current request URL + headers from the site's Network tab while viewing NBA props.
