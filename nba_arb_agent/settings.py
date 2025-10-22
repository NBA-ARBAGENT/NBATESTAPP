
import os
import json

# Polling / timezone
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "60"))
TIMEZONE = os.getenv("TIMEZONE", "America/Chicago")

# Global color bands (fallback) — absolute % diff to color mapping
BANDS_GLOBAL = [
    (0, 3, "#f8d7da"),     # <3%  (light red)
    (3, 5, "#fff3cd"),     # 3–5% (yellow)
    (5, 8, "#d4edda"),     # 5–8% (light green)
    (8, 1000, "#c3e6cb"),  # >8%  (green)
]

# Optional per-market color bands (override global if present)
# Format: {"PTS":[(0,3,"#..."),(3,5,"#..."),...], "REB":[...], ...}
PER_MARKET_BANDS = json.loads(os.getenv("PER_MARKET_BANDS", "{}"))

# Per-market thresholds (abs % diff) for flagging
THRESHOLDS = {
    "PTS": float(os.getenv("THR_PTS", "5")),
    "REB": float(os.getenv("THR_REB", "6")),
    "AST": float(os.getenv("THR_AST", "7")),
    "PRA": float(os.getenv("THR_PRA", "5")),
    "P+R": float(os.getenv("THR_PR", "6")),
    "PA":  float(os.getenv("THR_PA", "6")),
    "A+R": float(os.getenv("THR_AR", "6")),
}
DEFAULT_THRESHOLD = float(os.getenv("THR_DEFAULT", "6"))

# Providers toggles
ENABLE_PRIZEPICKS = True
ENABLE_UNDERDOG = True
ENABLE_PICK6 = True
ENABLE_DFSARMY = True

# History DB
DB_PATH = os.getenv("DB_PATH", "history.sqlite3")
MAX_HISTORY_ROWS = int(os.getenv("MAX_HISTORY_ROWS", "200000"))

# Alerts toggles / cooldown
ENABLE_ALERTS = os.getenv("ENABLE_ALERTS", "false").lower() == "true"
ALERT_COOLDOWN_SEC = int(os.getenv("ALERT_COOLDOWN_SEC", "900"))

# Slack
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "").strip()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

# Email (SMTP)
ENABLE_EMAIL_ALERTS = os.getenv("ENABLE_EMAIL_ALERTS", "false").lower() == "true"
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_FROM = os.getenv("SMTP_FROM", "")
SMTP_TO = os.getenv("SMTP_TO", "")  # comma-separated list

# Staking (fixed or kelly)
STAKING_MODE = os.getenv("STAKING_MODE", "fixed")
BANKROLL = float(os.getenv("BANKROLL", "1000"))
UNIT_SIZE = float(os.getenv("UNIT_SIZE", "25"))
PAYOUT_MULTIPLE = float(os.getenv("PAYOUT_MULTIPLE", "1.0"))
EDGE_PER_PCT_DIFF = float(os.getenv("EDGE_PER_PCT_DIFF", "0.003"))
MAX_KELLY_FRACTION = float(os.getenv("MAX_KELLY_FRACTION", "0.05"))
