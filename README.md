# LMI Dark Ship Detector

**Live Maritime Intelligence Dashboard | Irish Waters & NE Atlantic**

A real-time maritime surveillance dashboard that tracks vessel AIS transmissions, detects dark ships (vessels that stop broadcasting), and visualises live vessel positions on an interactive map. Built as a demonstration of maritime geospatial intelligence techniques relevant to satellite-based LMI systems.

---

## What It Does

- Tracks **20 simulated vessels** moving across Irish waters in real time
- Detects **dark ships** — vessels that were actively moving but suddenly stop transmitting AIS
- Shows live vessel positions on an **interactive Plotly Dash map** with 30-second auto-refresh
- Fires **automated alerts** for every dark ship detected
- Triggers a **Python antigravity Easter egg** for vessels silent over 60 minutes
- Stores full position history in a **SQLite database** for trail visualisation

---

## Tech Stack

| Component | Technology |
|---|---|
| Dashboard | Python, Plotly Dash, Dash Bootstrap Components |
| Database | SQLite (2-table schema) |
| AIS Simulation | Python (trigonometric vessel movement) |
| Map | Scattermapbox, OpenStreetMap |
| Alerts | Python logging + antigravity Easter egg |

---

## Project Structure

```
lmi-dark-ship-detector/
├── fake_collector.py      # Simulates 20 AIS vessels in Irish waters
├── collector.py           # Live AIS collector via aisstream.io WebSocket
├── dark_ship_detector.py  # Dark ship detection logic
├── alerts.py              # Alert system + antigravity Easter egg
├── dashboard.py           # Plotly Dash live dashboard
└── requirements.txt       # Python dependencies
```

---

## How to Run

**Install dependencies:**
```
pip install -r requirements.txt
```

**Terminal 1 — Start the vessel simulator:**
```
python fake_collector.py
```

**Terminal 2 — Launch the dashboard:**
```
python dashboard.py
```

Open your browser at: **http://localhost:8050**

---

## How Dark Ship Detection Works

Each simulated vessel broadcasts its AIS position every 5 seconds. After a random period, a vessel stops transmitting and goes dark. The detection logic queries the database for vessels whose last seen timestamp is older than the threshold, while their last known speed was above 0.5 knots meaning they were moving, not anchored.

Dark ships appear as red markers with a position trail on the map. Vessels silent for over 60 minutes trigger the antigravity Easter egg.

This mirrors real-world LMI dark ship detection where SAR satellite imagery is cross-referenced against AIS data to find vessels that have switched off their transponders.

---

## Live AIS Data (Optional)

This project uses simulated AIS data by default. To connect to real AIS data, sign up at aisstream.io, get an API key, and replace YOUR_AISSTREAM_API_KEY_HERE in collector.py. Then run collector.py instead of fake_collector.py.

---

## Background

Built as a portfolio project to demonstrate skills relevant to satellite-based maritime intelligence, including AIS data processing, dark ship detection logic, and geospatial visualisation. Inspired by techniques used in operational LMI systems.

---

## Author

**Humera Khan**
AI Software Engineer | Dublin, Ireland
GitHub: github.com/humeraxkhan
LinkedIn: linkedin.com/in/humeraxkhan
