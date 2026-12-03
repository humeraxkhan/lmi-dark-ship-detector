import sqlite3
from datetime import datetime, timedelta

DB_PATH = "ais_data.db"

NAV_STATUS = {
    0: "Underway (engine)", 1: "At anchor", 2: "Not under command",
    3: "Restricted manoeuvrability", 5: "Moored", 7: "Fishing",
    8: "Underway (sailing)", 15: "Not defined"
}

def get_dark_ships(threshold_minutes=1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    cutoff = (datetime.utcnow() - timedelta(minutes=threshold_minutes)).isoformat()
    c.execute("""
        SELECT mmsi, vessel_name, lat, lon, speed, course, nav_status, last_seen
        FROM latest_positions
        WHERE last_seen < ? AND speed > 0.5
        ORDER BY last_seen ASC
    """, (cutoff,))
    rows = c.fetchall()
    conn.close()
    now = datetime.utcnow()
    result = []
    for mmsi, name, lat, lon, speed, course, nav_status, last_seen in rows:
        last_dt = datetime.fromisoformat(last_seen)
        silence_mins = int((now - last_dt).total_seconds() / 60)
        result.append({
            "mmsi": mmsi,
            "vessel_name": name or "Unknown",
            "lat": lat, "lon": lon,
            "speed": round(speed, 1),
            "course": round(course, 1),
            "nav_status": NAV_STATUS.get(nav_status, "Unknown"),
            "last_seen": last_seen,
            "silence_mins": silence_mins,
        })
    return result

def get_active_vessels():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    cutoff = (datetime.utcnow() - timedelta(minutes=1)).isoformat()
    c.execute("""
        SELECT mmsi, vessel_name, lat, lon, speed, course, nav_status, last_seen
        FROM latest_positions
        WHERE last_seen >= ?
        ORDER BY last_seen DESC
    """, (cutoff,))
    rows = c.fetchall()
    conn.close()
    return [{
        "mmsi": mmsi,
        "vessel_name": name or "Unknown",
        "lat": lat, "lon": lon,
        "speed": round(speed, 1) if speed else 0,
        "course": round(course, 1) if course else 0,
        "nav_status": NAV_STATUS.get(nav_status, "Unknown"),
        "last_seen": last_seen,
    } for mmsi, name, lat, lon, speed, course, nav_status, last_seen in rows]

def get_vessel_trail(mmsi, max_points=15):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT lat, lon FROM vessel_positions
        WHERE mmsi = ?
        ORDER BY timestamp DESC LIMIT ?
    """, (mmsi, max_points))
    rows = c.fetchall()
    conn.close()
    return list(reversed(rows))
