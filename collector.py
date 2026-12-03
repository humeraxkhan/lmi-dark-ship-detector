import asyncio
import websockets
import json
import sqlite3
from datetime import datetime

API_KEY = "YOUR_AISSTREAM_API_KEY_HERE"
BOUNDING_BOXES = [[[48.0, -12.0], [56.0, 2.0]]]
DB_PATH = "ais_data.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS vessel_positions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mmsi TEXT NOT NULL,
            vessel_name TEXT,
            lat REAL, lon REAL,
            speed REAL, course REAL,
            nav_status INTEGER,
            timestamp TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS latest_positions (
            mmsi TEXT PRIMARY KEY,
            vessel_name TEXT,
            lat REAL, lon REAL,
            speed REAL, course REAL,
            nav_status INTEGER,
            last_seen TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("[DB] Initialised.")

def save_position(mmsi, name, lat, lon, speed, course, nav_status):
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO vessel_positions
        (mmsi, vessel_name, lat, lon, speed, course, nav_status, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (mmsi, name, lat, lon, speed, course, nav_status, now))
    c.execute("""
        INSERT INTO latest_positions
        (mmsi, vessel_name, lat, lon, speed, course, nav_status, last_seen)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(mmsi) DO UPDATE SET
            vessel_name = excluded.vessel_name,
            lat = excluded.lat, lon = excluded.lon,
            speed = excluded.speed, course = excluded.course,
            nav_status = excluded.nav_status,
            last_seen = excluded.last_seen
    """, (mmsi, name, lat, lon, speed, course, nav_status, now))
    conn.commit()
    conn.close()

async def stream_ais():
    init_db()
    count = 0
    print("[AIS] Connecting to aisstream.io...")
    async with websockets.connect("wss://stream.aisstream.io/v0/stream") as ws:
        sub = {
            "APIkey": API_KEY,
            "BoundingBoxes": BOUNDING_BOXES,
            "FilterMessageTypes": ["PositionReport"]
        }
        await ws.send(json.dumps(sub))
        print("[AIS] Subscribed. Streaming...\n")
        async for raw in ws:
            msg = json.loads(raw)
            if msg.get("MessageType") != "PositionReport":
                continue
            data = msg["Message"]["PositionReport"]
            meta = msg.get("MetaData", {})
            mmsi   = str(data.get("UserID", ""))
            lat    = data.get("Latitude", 0.0)
            lon    = data.get("Longitude", 0.0)
            speed  = data.get("Sog", 0.0)
            course = data.get("Cog", 0.0)
            status = data.get("NavigationalStatus", -1)
            name   = meta.get("ShipName", "").strip()
            if lat == 0.0 and lon == 0.0:
                continue
            save_position(mmsi, name, lat, lon, speed, course, status)
            count += 1
            if count % 50 == 0:
                print(f"[AIS] {count} fixes recorded...")

if __name__ == "__main__":
    asyncio.run(stream_ais())
