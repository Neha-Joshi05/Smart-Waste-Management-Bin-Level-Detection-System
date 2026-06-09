# ============================================================
# bin_simulator.py — Virtual Waste Bin Simulator
# PURPOSE: Simulates HC-SR04 ultrasonic sensor readings
#          for 6 bins across different city locations.
# INTERVIEW TIP: "HC-SR04 sends ultrasonic pulse, measures
#                 echo return time. Distance = (time × 0.034) / 2
#                 Fill % = ((bin_depth - distance) / bin_depth) × 100"
# ============================================================

import random
import math
from datetime import datetime

# ── Bin Configuration ─────────────────────────────────────────
# Each bin has a fixed location and depth
# INTERVIEW TIP: "In real systems each bin has a unique MQTT
#                 topic: smartbin/{bin_id}/data"
BINS = [
    {
        "id":       "bin_01",
        "name":     "Main Gate",
        "location": "Campus Gate A",
        "lat":      18.5204,
        "lon":      73.8567,
        "depth_cm": 60,   # bin height in cm
        "color":    "#58a6ff",
    },
    {
        "id":       "bin_02",
        "name":     "Canteen Area",
        "location": "Food Court",
        "lat":      18.5214,
        "lon":      73.8577,
        "depth_cm": 80,
        "color":    "#3fb950",
    },
    {
        "id":       "bin_03",
        "name":     "Library Block",
        "location": "Block B",
        "lat":      18.5194,
        "lon":      73.8557,
        "depth_cm": 50,
        "color":    "#f0883e",
    },
    {
        "id":       "bin_04",
        "name":     "Sports Ground",
        "location": "Ground Floor",
        "lat":      18.5224,
        "lon":      73.8587,
        "depth_cm": 100,
        "color":    "#bc8cff",
    },
    {
        "id":       "bin_05",
        "name":     "Parking Lot",
        "location": "Parking Zone C",
        "lat":      18.5184,
        "lon":      73.8547,
        "depth_cm": 70,
        "color":    "#d29922",
    },
    {
        "id":       "bin_06",
        "name":     "Admin Block",
        "location": "Block A",
        "lat":      18.5234,
        "lon":      73.8597,
        "depth_cm": 60,
        "color":    "#f85149",
    },
]

# ── Fill Level Thresholds ─────────────────────────────────────
THRESHOLD_WARN  = 60   # % — yellow warning
THRESHOLD_FULL  = 80   # % — red alert
THRESHOLD_CRIT  = 95   # % — critical overflow risk

# ── Bin fill accumulation (simulates waste building up) ───────
_fill_levels = {}
_directions  = {}  # filling or emptying direction per bin

def _init_bins():
    for b in BINS:
        _fill_levels[b["id"]] = random.uniform(10, 40)
        _directions[b["id"]]  = 1  # start filling


def get_bin_status(fill_pct: float) -> tuple:
    """
    Returns (status_label, status_color) based on fill percentage.
    INTERVIEW TIP: "This maps sensor data to actionable status —
                    core pattern in all monitoring systems."
    """
    if fill_pct >= THRESHOLD_CRIT:
        return "CRITICAL",  "#7e0023"
    elif fill_pct >= THRESHOLD_FULL:
        return "FULL",      "#f85149"
    elif fill_pct >= THRESHOLD_WARN:
        return "HALF FULL", "#d29922"
    elif fill_pct >= 20:
        return "MODERATE",  "#f0883e"
    else:
        return "EMPTY",     "#3fb950"


def generate_bin_data(time_step: int) -> list:
    """
    Generates one reading for all 6 bins.
    Each bin fills at a different rate and resets when emptied.
    Simulates real collection crew emptying bins.
    """
    if not _fill_levels:
        _init_bins()

    readings = []

    for b in BINS:
        bid = b["id"]

        # Slowly fill the bin with random noise
        fill_rate = random.uniform(0.3, 1.2)  # % per step
        _fill_levels[bid] += fill_rate * _directions[bid]

        # Simulate bin being emptied when critically full
        if _fill_levels[bid] >= 98:
            _fill_levels[bid] = random.uniform(5, 15)  # emptied!
            _directions[bid]  = 1

        # Clamp to 0-100
        _fill_levels[bid] = max(0, min(100, _fill_levels[bid]))

        fill_pct = round(_fill_levels[bid], 1)

        # Calculate simulated ultrasonic distance
        # distance = bin_depth × (1 - fill/100)
        distance_cm = round(b["depth_cm"] * (1 - fill_pct / 100), 1)

        status, status_color = get_bin_status(fill_pct)

        readings.append({
            "id":          bid,
            "name":        b["name"],
            "location":    b["location"],
            "lat":         b["lat"],
            "lon":         b["lon"],
            "color":       b["color"],
            "depth_cm":    b["depth_cm"],
            "distance_cm": distance_cm,
            "fill_pct":    fill_pct,
            "status":      status,
            "status_color":status_color,
            "timestamp":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

    return readings


def get_summary(bins: list) -> dict:
    """Returns fleet-level summary statistics."""
    total   = len(bins)
    full    = sum(1 for b in bins if b["fill_pct"] >= THRESHOLD_FULL)
    warn    = sum(1 for b in bins if THRESHOLD_WARN <= b["fill_pct"] < THRESHOLD_FULL)
    empty   = sum(1 for b in bins if b["fill_pct"] < 20)
    avg_fill= round(sum(b["fill_pct"] for b in bins) / total, 1)

    return {
        "total":    total,
        "full":     full,
        "warning":  warn,
        "empty":    empty,
        "avg_fill": avg_fill,
    }


def check_alerts(bins: list) -> list:
    """
    Generates alert messages for bins needing attention.
    INTERVIEW TIP: "Alert logic mirrors real MQTT-based
                    notification systems — when threshold
                    crossed, publish to alert topic."
    """
    alerts = []
    for b in bins:
        if b["fill_pct"] >= THRESHOLD_CRIT:
            alerts.append(f"CRITICAL: {b['name']} ({b['location']}) at {b['fill_pct']}% — OVERFLOW RISK!")
        elif b["fill_pct"] >= THRESHOLD_FULL:
            alerts.append(f"FULL: {b['name']} ({b['location']}) at {b['fill_pct']}% — Schedule pickup NOW")
        elif b["fill_pct"] >= THRESHOLD_WARN:
            alerts.append(f"WARNING: {b['name']} ({b['location']}) at {b['fill_pct']}% — Pickup soon")
    return alerts