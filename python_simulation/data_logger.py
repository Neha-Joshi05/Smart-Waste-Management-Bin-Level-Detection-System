# ============================================================
# data_logger.py — CSV Logger for all bin readings
# ============================================================

import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "..", "data", "bin_log.csv")

HEADERS = [
    "timestamp", "bin_id", "bin_name", "location",
    "fill_pct", "distance_cm", "status", "alerts"
]


def init_logger():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=HEADERS).writeheader()


def log_readings(bins: list, alerts: list):
    alert_map = {}
    for a in alerts:
        for b in bins:
            if b["name"] in a or b["location"] in a:
                clean = a.encode("ascii", "ignore").decode("ascii").strip()
                alert_map[b["id"]] = clean

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        for b in bins:
            writer.writerow({
                "timestamp":   b["timestamp"],
                "bin_id":      b["id"],
                "bin_name":    b["name"],
                "location":    b["location"],
                "fill_pct":    b["fill_pct"],
                "distance_cm": b["distance_cm"],
                "status":      b["status"],
                "alerts":      alert_map.get(b["id"], "None"),
            })


def get_recent_logs(n=60):
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[-n:]