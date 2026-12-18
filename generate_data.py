from pathlib import Path
import random
import pandas as pd

OUT = Path("data/mesures_meteo.csv")
OUT.parent.mkdir(exist_ok=True)

random.seed(42)
stations = [
    ("ST001", "Station Centre", "Casablanca", 33.5731, -7.5898),
    ("ST002", "Station Nord", "Tanger", 35.7595, -5.8340),
    ("ST003", "Station Atlas", "Marrakech", 31.6295, -7.9811),
    ("ST004", "Station Littoral", "Agadir", 30.4278, -9.5981),
    ("ST005", "Station Est", "Fès", 34.0331, -5.0003),
]
rows = []
timestamps = pd.date_range("2026-01-01", periods=2000, freq="h", tz="UTC")

for station_id, nom, ville, lat, lon in stations:
    for ts in timestamps:
        seasonal = 8 * __import__("math").sin(2 * __import__("math").pi * ts.dayofyear / 365)
        temp = random.gauss(20 + seasonal, 4)
        humidity = min(100, max(10, random.gauss(58, 15)))
        pressure = random.gauss(1013, 8)
        wind = max(0, random.gauss(14, 7))
        rain = max(0, random.gauss(0.7, 1.5))
        rows.append({
            "station_id": station_id, "station_name": nom, "city": ville,
            "latitude": lat, "longitude": lon, "timestamp": ts.isoformat(),
            "temperature": round(temp, 2), "humidity": round(humidity, 2),
            "pressure": round(pressure, 2), "wind_speed": round(wind, 2),
            "precipitation": round(rain, 2)
        })

# Quelques valeurs volontairement incohérentes pour tester la détection.
for i in range(0, len(rows), 1700):
    rows[i]["temperature"] = 89.0

pd.DataFrame(rows).to_csv(OUT, index=False)
print(f"{len(rows)} mesures générées dans {OUT}")
