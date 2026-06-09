# ============================================================
# main.py — Terminal Simulation Runner
# HOW TO RUN: python main.py
# ============================================================

import time
from python_simulation.bin_simulator import (
    generate_bin_data, check_alerts, get_summary
)
from python_simulation.data_logger import init_logger, log_readings


def main():
    print("\n" + "=" * 65)
    print("   Smart Waste Management & Bin Level Detection System")
    print("   Simulation running... Press CTRL+C to stop")
    print("=" * 65 + "\n")

    init_logger()
    step = 0

    # Status bar characters
    BAR = {"EMPTY": " ", "MODERATE": "=", "HALF FULL": "=",
           "FULL": "#", "CRITICAL": "!"}

    try:
        while True:
            step += 1
            bins   = generate_bin_data(step)
            alerts = check_alerts(bins)
            log_readings(bins, alerts)
            summary = get_summary(bins)

            print(f"[Step {step:04d}] {bins[0]['timestamp']}")
            print(f"  Fleet: {summary['total']} bins | "
                  f"Full: {summary['full']} | "
                  f"Warning: {summary['warning']} | "
                  f"Avg Fill: {summary['avg_fill']}%")
            print()

            for b in bins:
                bar_len = int(b["fill_pct"] / 5)
                bar     = "#" * bar_len + "-" * (20 - bar_len)
                print(f"  [{b['id']}] {b['name']:15s} "
                      f"|{bar}| {b['fill_pct']:5.1f}% "
                      f"[{b['status']:9s}] "
                      f"{b['distance_cm']} cm")

            if alerts:
                print("\n  ALERTS:")
                for a in alerts:
                    print(f"    >> {a}")
            else:
                print("\n  All bins within normal levels")

            print()
            time.sleep(2)

    except KeyboardInterrupt:
        print("\nStopped. Data saved to data/bin_log.csv")


if __name__ == "__main__":
    main()