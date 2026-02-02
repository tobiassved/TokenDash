from flask import Flask, render_template_string, jsonify
import subprocess
import json
import os
from datetime import datetime

app = Flask(__name__)

DAILY_BUDGET_KR = 5.0  # ~5 kr per dag
WARNING_LEVEL = DAILY_BUDGET_KR * 0.5  # 50% = 2.50 kr
HISTORY_FILE = "/tmp/token_history.json"

def load_history():
    """Load historical usage from file"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return {"total_kr": 0.0, "sessions": []}
    return {"total_kr": 0.0, "sessions": []}

def save_history(data):
    """Save historical usage to file"""
    with open(HISTORY_FILE, 'w') as f:
        json.dump(data, f)

def get_token_usage():
    """Fetch current token usage via OpenClaw session_status"""
    try:
        result = subprocess.run(
            ["openclaw", "session_status"],
            capture_output=True,
            text=True,
            timeout=5
        )
        # Try to parse JSON or extract numbers from output
        # Looking for token cost info
        if result.stdout:
            lines = result.stdout.split('\n')
            for line in lines:
                if 'cost' in line.lower() or 'kr' in line.lower():
                    # Try to extract number
                    import re
                    numbers = re.findall(r'[\d.]+', line)
                    if numbers:
                        return float(numbers[0])
        return 0.0
    except Exception as e:
        return 0.0

@app.route('/')
def dashboard():
    usage = get_token_usage()
    percent = (usage / DAILY_BUDGET_KR * 100) if DAILY_BUDGET_KR > 0 else 0
    percent = min(100, max(0, percent))
    
    # Determine status
    if usage >= DAILY_BUDGET_KR:
        status = "KRITISK"
        status_class = "status-critical"
        bar_class = "progress-fill critical"
    elif usage >= WARNING_LEVEL:
        status = "VARNING"
        status_class = "status-warning"
        bar_class = "progress-fill warning"
    else:
        status = "OK"
        status_class = "status-ok"
        bar_class = "progress-fill"
    
    html_template = '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta http-equiv="refresh" content="30">
        <title>Token Dashboard</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f5f5f5; padding: 20px; }
            .container { max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; padding: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #333; margin-bottom: 30px; font-size: 24px; }
            .stat { margin-bottom: 20px; }
            .stat-label { color: #666; font-size: 14px; margin-bottom: 8px; }
            .stat-value { color: #333; font-size: 20px; font-weight: bold; }
            .progress-bar { width: 100%; height: 30px; background: #e0e0e0; border-radius: 8px; overflow: hidden; margin-top: 10px; }
            .progress-fill { height: 100%; background: #4CAF50; transition: all 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 12px; }
            .progress-fill.warning { background: #ff9800; }
            .progress-fill.critical { background: #f44336; }
            .timestamp { color: #999; font-size: 12px; margin-top: 20px; text-align: center; }
            .status-ok { color: #4CAF50; }
            .status-warning { color: #ff9800; }
            .status-critical { color: #f44336; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌸 Token Dashboard</h1>
            
            <div class="stat">
                <div class="stat-label">Aktuell förbrukning (idag)</div>
                <div class="stat-value">{{ usage|round(2) }} kr</div>
            </div>
            
            <div class="stat">
                <div class="stat-label">Daglig budget</div>
                <div class="stat-value">{{ budget|round(2) }} kr</div>
            </div>
            
            <div class="stat">
                <div class="stat-label">Varningsnivå (50%)</div>
                <div class="stat-value">{{ warning|round(2) }} kr</div>
            </div>
            
            <div class="stat">
                <div class="stat-label">Status</div>
                <div class="stat-value"><span class="{{ status_class }}">{{ status_emoji }} {{ status }}</span></div>
            </div>
            
            <div class="progress-bar">
                <div class="{{ bar_class }}" style="width: {{ percent|round(1) }}%;">{{ percent|round(0)|int }}%</div>
            </div>
            
            <div class="timestamp">Uppdaterad: {{ timestamp }}</div>
        </div>
    </body>
    </html>
    '''
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_emoji = "✓" if status == "OK" else "⚠" if status == "VARNING" else "✕"
    return render_template_string(html_template, 
                                 usage=usage, 
                                 budget=DAILY_BUDGET_KR,
                                 warning=WARNING_LEVEL,
                                 percent=percent,
                                 status=status,
                                 status_emoji=status_emoji,
                                 timestamp=timestamp)

@app.route('/report')
def report():
    """Return JSON report for automated status updates"""
    usage = get_token_usage()
    percent = (usage / DAILY_BUDGET_KR * 100) if DAILY_BUDGET_KR > 0 else 0
    percent = min(100, max(0, percent))
    remaining = DAILY_BUDGET_KR - usage
    
    # Load and update history
    history = load_history()
    history["current_session_kr"] = usage
    history["last_updated"] = datetime.now().isoformat()
    save_history(history)
    
    total_usage = history.get("total_kr", 0.0) + usage
    
    # Determine status
    if usage >= DAILY_BUDGET_KR:
        status = "KRITISK"
    elif usage >= WARNING_LEVEL:
        status = "VARNING"
    else:
        status = "OK"
    
    return jsonify({
        "status": status,
        "usage_kr": round(usage, 2),
        "total_usage_kr": round(total_usage, 2),
        "budget_kr": DAILY_BUDGET_KR,
        "warning_level_kr": WARNING_LEVEL,
        "remaining_kr": round(remaining, 2),
        "percent": round(percent, 1),
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Token Dashboard startar på http://localhost:5555")
    app.run(host='127.0.0.1', port=5555, debug=False)
