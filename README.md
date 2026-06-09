# 🗑️ Smart Waste Management & Bin Level Detection System

> Real-time IoT-based bin level monitoring for 6 bins across
> a smart campus — with fill alerts, map visualization, and
> automated collection notifications.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![IoT](https://img.shields.io/badge/IoT-Smart%20City-orange)

## 🌐 Live Demo
👉 **[https://smart-waste-management.onrender.com](https://smart-waste-management.onrender.com)**

---

## ✨ Features
- 🗑️ **6 Smart Bins** monitored simultaneously
- 📏 **Ultrasonic Simulation** — HC-SR04 distance to fill %
- 🗺️ **Live Map** — bin locations with color-coded markers
- 📊 **Fill Level Charts** — trend + per-bin bar chart
- 🚨 **Collection Alerts** — Warning / Full / Critical levels
- 📁 **CSV Logging** — complete history saved

---

## 🚀 How to Run

```bash
git clone https://github.com/Neha-Joshi05/Smart-Waste-Management-Bin-Level-Detection-System.git
cd Smart-Waste-Management-Bin-Level-Detection-System
pip install -r requirements.txt

python main.py              # terminal only
python dashboard/app.py     # live dashboard → http://localhost:5000
```

---

## 🎤 Key Interview Answer

**Q: How is fill percentage calculated?**
> Fill % = ((Bin Depth - Measured Distance) / Bin Depth) × 100
> HC-SR04 measures distance from sensor to waste surface.
> As bin fills, distance decreases and fill % increases.

---

## 👤 Author
NEHA JOSHI
- GitHub: https://github.com/Neha-Joshi05/Smart-Waste-Management-Bin-Level-Detection-System.git
- LinkedIn: https://www.linkedin.com/in/neha-joshi-0851a2322?utm_source=share_via&utm_content=profile&utm_medium=member_android

---

## ⭐ Star this repo if you found it helpful!