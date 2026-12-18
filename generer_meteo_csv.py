
import csv
import random
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ---------------- CONFIGURATION ----------------

START = datetime(2026, 12, 17, 0, 0, 0, tzinfo=timezone.utc)
END_EXCLUSIVE = datetime(2028, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

TOTAL_MEASUREMENTS = 30_000
RANDOM_SEED = 42

STATIONS = [
    ("ST001", "Casablanca", 33.5731, -7.5898, 20.0),
    ("ST002", "Rabat", 34.0209, -6.8416, 19.0),
    ("ST003", "Marrakech", 31.6295, -7.9811, 23.0),
    ("ST004", "Fes", 34.0331, -5.0003, 19.0),
    ("ST005", "Tanger", 35.7595, -5.8340, 18.0),
    ("ST006", "Agadir", 30.4278, -9.5981, 22.0),
    ("ST007", "Oujda", 34.6814, -1.9086, 20.0),
    ("ST008", "Meknes", 33.8935, -5.5473, 19.0),
    ("ST009", "Kenitra", 34.2610, -6.5802, 19.0),
    ("ST010", "Tetouan", 35.5785, -5.3684, 18.0),
    ("ST011", "Safi", 32.2994, -9.2372, 20.0),
    ("ST012", "Essaouira", 31.5085, -9.7595, 20.0),
    ("ST013", "Laayoune", 27.1253, -13.1625, 23.0),
    ("ST014", "Errachidia", 31.9314, -4.4266, 22.0),
    ("ST015", "Beni Mellal", 32.3373, -6.3498, 20.0),
]

COLUMNS = [
    "station_id", "station_name", "city", "latitude", "longitude",
    "timestamp", "temperature", "humidity", "pressure",
    "wind_speed", "precipitation"
]


def main():
    random.seed(RANDOM_SEED)

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "mesures_meteo.csv"

    total_seconds = int((END_EXCLUSIVE - START).total_seconds())

    print("Génération du fichier CSV...")
    print("Aucune connexion à Cassandra.")

    with output_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()

        for i in range(1, TOTAL_MEASUREMENTS + 1):
            station_id, city, lat, lon, base_temp = random.choice(STATIONS)

            instant = START + timedelta(
                seconds=random.randrange(total_seconds)
            )

            day_of_year = instant.timetuple().tm_yday

            seasonal = 9.0 * math.sin(
                2.0 * math.pi * (day_of_year - 110) / 365.0
            )

            temperature = round(
                base_temp + seasonal + random.gauss(0, 4), 2
            )
            humidity = max(15, min(100, int(random.gauss(65, 15))))
            pressure = round(random.uniform(990, 1030), 2)
            wind_speed = round(max(0, random.gauss(18, 10)), 2)

            precipitation = round(
                random.expovariate(1 / 2.5)
                if random.random() < 0.18 else 0.0,
                2
            )

            writer.writerow({
                "station_id": station_id,
                "station_name": f"Station {city}",
                "city": city,
                "latitude": lat,
                "longitude": lon,
                "timestamp": instant.isoformat(),
                "temperature": temperature,
                "humidity": humidity,
                "pressure": pressure,
                "wind_speed": wind_speed,
                "precipitation": precipitation
            })

            if i % 5000 == 0:
                print(f"{i:,}/{TOTAL_MEASUREMENTS:,} lignes générées")

    print("\nTERMINÉ !")
    print(f"Fichier : {output_file}")
    print(f"Mesures : {TOTAL_MEASUREMENTS:,}")
    print(f"Stations : {len(STATIONS)}")
    print("Période : 2026-12-17 au 2027-12-31 inclus")


if __name__ == "__main__":
    main()
