# Token Dashboard

OpenClaw token usage monitor with real-time dashboard and Telegram reporting.

## Overview

A Flask-based dashboard that monitors token consumption for OpenClaw sessions, displays budget status, and sends automatic reports to Telegram.

**Features:**
- Real-time token usage tracking
- Daily budget monitoring (5 kr/day)
- Warning level alerts (50% of budget)
- HTML dashboard on `localhost:5555`
- JSON API endpoint for reporting
- Telegram integration via OpenClaw cron

## Setup

```bash
cd /root/projects/token-dashboard
pip install flask
python3 app.py
```

The dashboard runs on: **http://127.0.0.1:5555/**

### API Endpoint

`GET /report` returns JSON:
```json
{
  "status": "OK|VARNING|KRITISK",
  "usage_kr": 0.75,
  "budget_kr": 5.0,
  "remaining_kr": 4.25,
  "percent": 15,
  "timestamp": "2026-02-02T14:30:00"
}
```

## Telegram Integration

Ulla-Bella (OpenClaw assistant) monitors the dashboard and sends formatted reports:

```
🌸 TOKEN DASHBOARD

✅ Status: OK

██░░░░░░░░ 15% av budget

Idag:        0.75 kr / 5.00 kr
Återst:      4.25 kr (85%)
Total:       0.75 kr (alla sessioner)
```

Reports are sent:
- On-demand when user asks for "token" status
- Automatically once per afternoon
- Via Telegram to configured user

## Configuration

- **Daily Budget:** `DAILY_BUDGET_KR = 5.0` (in app.py)
- **Warning Level:** 50% of daily budget (2.50 kr)
- **History File:** `/tmp/token_history.json`

## Files

- `app.py` - Flask application
- `README.md` - This file

## Author

Created by Ulla-Bella for Tobias Svedman, 2026-02-02
