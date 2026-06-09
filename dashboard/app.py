# ============================================================
# dashboard/app.py — Flask Live Dashboard
# HOW TO RUN: python dashboard/app.py
# Open: http://localhost:5000
# ============================================================

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, render_template, jsonify
from python_simulation.bin_simulator import (
    generate_bin_data, check_alerts, get_summary
)
from python_simulation.data_logger import init_logger, log_readings, get_recent_logs
import threading
import time

app = Flask(__name__)

latest_bins    = []
latest_alerts  = []
latest_summary = {}
data_lock      = threading.Lock()
step_counter   = [0]


def background_simulator():
    init_logger()
    while True:
        step_counter[0] += 1
        bins    = generate_bin_data(step_counter[0])
        alerts  = check_alerts(bins)
        summary = get_summary(bins)
        log_readings(bins, alerts)

        with data_lock:
            latest_bins[:]   = bins
            latest_alerts[:] = alerts
            latest_summary.update(summary)

        time.sleep(3)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/latest")
def api_latest():
    with data_lock:
        return jsonify({
            "bins":    list(latest_bins),
            "alerts":  list(latest_alerts),
            "summary": dict(latest_summary),
        })


@app.route("/api/history")
def api_history():
    return jsonify(get_recent_logs(60))


t = threading.Thread(target=background_simulator, daemon=True)
t.start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)