
import time
import json
import requests
import smtplib
from email.mime.text import MIMEText
from settings import (ENABLE_ALERTS, SLACK_WEBHOOK_URL, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
                      ALERT_COOLDOWN_SEC, ENABLE_EMAIL_ALERTS, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM, SMTP_TO,
                      STAKING_MODE, BANKROLL, UNIT_SIZE, PAYOUT_MULTIPLE, EDGE_PER_PCT_DIFF, MAX_KELLY_FRACTION)

_last_sent = {}  # key -> ts

def _cooldown_ok(key: str) -> bool:
    ts = _last_sent.get(key, 0)
    return (time.time() - ts) >= ALERT_COOLDOWN_SEC

def _mark_sent(key: str):
    _last_sent[key] = time.time()

def _post_slack(text: str):
    if not SLACK_WEBHOOK_URL: return
    try:
        requests.post(SLACK_WEBHOOK_URL, json={"text": text}, timeout=10)
    except Exception as e:
        print("Slack error:", e)

def _post_telegram(text: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID: return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=10)
    except Exception as e:
        print("Telegram error:", e)

def _send_email(subject: str, body: str):
    if not ENABLE_EMAIL_ALERTS or not SMTP_HOST or not SMTP_FROM or not SMTP_TO:
        return
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = SMTP_FROM
        msg["To"] = SMTP_TO

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.starttls()
            if SMTP_USER and SMTP_PASS:
                server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_FROM, SMTP_TO.split(","), msg.as_string())
    except Exception as e:
        print("Email error:", e)

def stake_suggestion(abs_pct_diff: float):
    if STAKING_MODE.lower() == "kelly":
        edge_ev = EDGE_PER_PCT_DIFF * abs_pct_diff  # e.g., 0.003 * 8% = 0.024 EV
        p = 0.5 + edge_ev/2
        p = min(max(p, 0.01), 0.99)
        b = PAYOUT_MULTIPLE
        q = 1 - p
        f = (b*p - q)/b if b > 0 else 0.0
        f = max(0.0, min(f, MAX_KELLY_FRACTION))
        return ("kelly", round(BANKROLL * f, 2), f"Kelly fraction≈{round(f*100,2)}% of bankroll")
    else:
        return ("fixed", UNIT_SIZE, f"{UNIT_SIZE} units (fixed)")

def maybe_alert(row: dict):
    if not ENABLE_ALERTS: return
    key = f"{row['player_name']}|{row['market_type']}|{row['source']}"
    if not _cooldown_ok(key): return

    abs_pct = abs(row.get("pct_diff", 0.0))
    mode, amt, note = stake_suggestion(abs_pct)
    subject = f"Discrepancy: {row['player_name']} {row['market_type']} ({row['pct_diff']}%)"
    text = (
        f"Source: {row['source']}  Line: {row['line']}  Median: {row['median_line']}\n"
        f"Δ%: {row['pct_diff']}%   Suggested stake: {amt} ({mode}) — {note}"
    )
    _post_slack(subject + "\n" + text)
    _post_telegram(subject + "\n" + text)
    _send_email(subject, text)
    _mark_sent(key)
