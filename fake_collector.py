import sqlite3
import random
import time
from datetime import datetime
import math

DB_PATH = "ais_data.db"

# ── Realistic vessel names ────────────────────────────────────────────────────
VESSEL_NAMES = [
    "MV CELTIC HORIZON", "MV IRISH PIONEER", "MV ATLANTIC BRIDGE",
    "MV DUBLIN BAY", "MV SHANNON SPIRIT", "MV CORK TRADER",
    "MV GALWAY STAR", "MV NEPTUNE GLORY", "MV OCEAN WANDERER",
    "MV EMERALD SEA", "MV LIMERICK LIGHT", "MV WEXFORD WAVE",
    "MV BANTRY BREEZE", "MV KINSALE KING", "MV WATERFORD WIND",
    "MV DINGLE DAWN", "MV SLIGO BAY", "MV DONEGAL DREAM",
    "MV WICKLOW ROSE", "MV ARKLOW ARROW",
]

# ── Start positions scattered around Irish waters ─────────────────────────────
def random_irish_position():
    lat = random.uniform(51.0, 55.5)
    lon = random.uniform(-11.0, -5.5)
    return lat, lon

# ── Build vessel fleet ────────────────────────────────────────────────────────
class Vessel:
    def __init__(self, mmsi, name):
        self.mmsi       = mmsi
        self.name       = name
        self.lat, self.lon = random_irish_position()
        self.speed      = random.uniform(5.0, 18.0)   # knots
        self.course     = random.uniform(0, 360)       # degrees
        self.nav_status = random.choice([0, 0, 0, 1, 7])  # mostly underway
        self.dark       = False   # will go dark after a while
        self.dark_timer = random.randint(60, 180)      # seconds until going dark
        self.elapsed    = 0

    def move(self, seconds=5):
        """Move the vessel along its course."""
        if self.dark:
            return  # dark ships stop transmitting — no updates

        # Convert knots to degrees per second (rough approximation)
        speed_deg_per_sec = (self.speed * 0.000277) / 60
        distance = speed_deg_per_sec * seconds

        # Move in the direction of course
        rad = math.radians(self.course)
        self.lat += distance * math.cos(rad)
        self.lon += distance * math.sin(rad)

        # Slight random course wobble (realistic)
        self.course += random.uniform(-2, 2)
        self.course  = self.course % 360

        # Keep inside Irish waters bounds — bounce off edges
        if self.lat < 50.5 or self.lat > 56.0:
            self.course = (180 - self.course) % 360
        if self.lon < -12.0 or self.lon > -4.0:
            self.course = (360 - self.course) % 360

        # Count down to going dark
        self.elapsed += seconds
        if self.elapsed >= self.dark_timer and not self.dark:
            self.dark = True
            print(f"[SIM] 🔴 {self.name} (MMSI: {self.mmsi}) has gone DARK")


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


def save_position(vessel):
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO vessel_positions
        (mmsi, vessel_name, lat, lon, speed, course, nav_status, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (vessel.mmsi, vessel.name, vessel.lat, vessel.lon,
          vessel.speed, vessel.course, vessel.nav_status, now))
    c.execute("""
        INSERT INTO latest_positions
        (mmsi, vessel_name, lat, lon, speed, course, nav_status, last_seen)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(mmsi) DO UPDATE SET
            vessel_name = excluded.vessel_name,
            lat         = excluded.lat,
            lon         = excluded.lon,
            speed       = excluded.speed,
            course      = excluded.course,
            nav_status  = excluded.nav_status,
            last_seen   = excluded.last_seen
    """, (vessel.mmsi, vessel.name, vessel.lat, vessel.lon,
          vessel.speed, vessel.course, vessel.nav_status, now))
    conn.commit()
    conn.close()


def run_simulation():
    init_db()

    # Create fleet of 20 vessels
    fleet = [
        Vessel(mmsi=str(250000000 + i), name=VESSEL_NAMES[i])
        for i in range(len(VESSEL_NAMES))
    ]

    print(f"[SIM] Starting simulation with {len(fleet)} vessels in Irish waters")
    print(f"[SIM] Vessels will randomly go dark during the simulation")
    print(f"[SIM] Open dashboard after 1-2 minutes\n")

    tick = 0
    while True:
        for vessel in fleet:
            vessel.move(seconds=5)
            if not vessel.dark:
                save_position(vessel)

        tick += 1
        active = sum(1 for v in fleet if not v.dark)
        dark   = sum(1 for v in fleet if v.dark)

        if tick % 10 == 0:
            print(f"[SIM] Tick {tick} | Active: {active} | Dark: {dark}")

        time.sleep(5)  # update every 5 seconds


if __name__ == "__main__":
    run_simulation()
