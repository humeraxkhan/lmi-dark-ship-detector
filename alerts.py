import webbrowser

_antigravity_fired = set()

def check_and_alert(dark_ships):
    for ship in dark_ships:
        mins = ship['silence_mins']
        name = ship['vessel_name']
        mmsi = ship['mmsi']
        print(f"\n⚠  DARK SHIP │ {name:<25} │ MMSI: {mmsi}")
        print(f"   Position  │ {ship['lat']:.4f}°N, {ship['lon']:.4f}°E")
        print(f"   Last seen │ {ship['last_seen']} UTC  ({mins} min ago)")
        print(f"   Speed     │ {ship['speed']} kn  │  Course: {ship['course']}°")
        if mins > 60 and mmsi not in _antigravity_fired:
            _antigravity_fired.add(mmsi)
            print(f"\n   🚀 {name} has been silent for {mins} minutes.")
            print(f"   At this point, antigravity is the most likely explanation.")
            print(f"   Launching protocol...\n")
            try:
                import antigravity
            except Exception:
                webbrowser.open("https://xkcd.com/353/")
