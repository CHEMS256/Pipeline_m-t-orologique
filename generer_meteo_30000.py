import random
from datetime import datetime, timedelta, timezone

from cassandra.cluster import Cluster

# ---------------- CONFIGURATION ----------------
CASSANDRA_HOST = "172.29.232.152"
CASSANDRA_PORT = 9042
KEYSPACE = "meteo_db"

START = datetime(2026, 12, 17, 0, 0, 0, tzinfo=timezone.utc)
END_EXCLUSIVE = datetime(2028, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

TOTAL_MEASUREMENTS = 30_000
RANDOM_SEED = 42

# 15 stations in Morocco: ID, city, latitude, longitude, average temperature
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


def main():
    random.seed(RANDOM_SEED)

    print("Connexion à Cassandra...")
    cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT)
    session = cluster.connect(KEYSPACE)

    insert_station = session.prepare("""
        INSERT INTO stations
        (station_id, station_name, city, latitude, longitude)
        VALUES (?, ?, ?, ?, ?)
    """)

    insert_by_station = session.prepare("""
        INSERT INTO weather_by_station
        (station_id, log_date, timestamp, city, humidity, precipitation,
         pressure, temperature, wind_speed)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """)

    insert_by_city = session.prepare("""
        INSERT INTO weather_by_city
        (city, log_date, timestamp, humidity, precipitation, pressure,
         station_id, temperature, wind_speed)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """)

    insert_anomaly = session.prepare("""
        INSERT INTO anomalies_by_day
        (log_date, station_id, timestamp, anomaly_type, measured_value, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """)

    try:
        # Insert/update the 15 station records (no table is deleted).
        for station_id, city, lat, lon, _base_temp in STATIONS:
            session.execute(insert_station, (
                station_id, f"Station {city}", city, lat, lon
            ))
        print("15 stations enregistrées.")

        total_seconds = int((END_EXCLUSIVE - START).total_seconds())
        anomalies_count = 0

        print(f"Génération et insertion de {TOTAL_MEASUREMENTS:,} mesures...")
        for i in range(1, TOTAL_MEASUREMENTS + 1):
            station_id, city, _lat, _lon, base_temp = random.choice(STATIONS)

            # Random instant in the inclusive requested period.
            instant = START + timedelta(seconds=random.randrange(total_seconds))
            log_date = instant.date()
            day_of_year = instant.timetuple().tm_yday

            # Simple seasonal temperature pattern, with realistic random variation.
            seasonal = 9.0 * __import__("math").sin(
                2.0 * __import__("math").pi * (day_of_year - 110) / 365.0
            )
            temperature = round(base_temp + seasonal + random.gauss(0, 4), 2)
            humidity = max(15, min(100, int(random.gauss(65, 15))))
            pressure = round(random.uniform(990, 1030), 2)
            wind_speed = round(max(0, random.gauss(18, 10)), 2)
            precipitation = round(
                random.expovariate(1 / 2.5) if random.random() < 0.18 else 0.0,
                2
            )

            # Same measurement is stored in both query-oriented tables.
            session.execute(insert_by_station, (
                station_id, log_date, instant, city, humidity,
                precipitation, pressure, temperature, wind_speed
            ))
            session.execute(insert_by_city, (
                city, log_date, instant, humidity, precipitation, pressure,
                station_id, temperature, wind_speed
            ))

            # Simple anomaly rules for the project demonstration.
            anomaly_type = None
            description = None
            measured_value = None

            if temperature >= 40:
                anomaly_type = "High Temperature"
                description = "Temperature is at least 40 degrees Celsius"
                measured_value = temperature
            elif temperature <= -5:
                anomaly_type = "Low Temperature"
                description = "Temperature is at most -5 degrees Celsius"
                measured_value = temperature
            elif wind_speed >= 60:
                anomaly_type = "High Wind"
                description = "Wind speed is at least 60 km/h"
                measured_value = wind_speed
            elif precipitation >= 20:
                anomaly_type = "Heavy Precipitation"
                description = "Precipitation is at least 20 mm"
                measured_value = precipitation

            if anomaly_type is not None:
                session.execute(insert_anomaly, (
                    log_date, station_id, instant, anomaly_type,
                    measured_value, description
                ))
                anomalies_count += 1

            if i % 1000 == 0:
                print(f"{i:,}/{TOTAL_MEASUREMENTS:,} mesures insérées...")

        print("\nTERMINÉ !")
        print(f"Mesures générées : {TOTAL_MEASUREMENTS:,}")
        print(f"Stations : {len(STATIONS)}")
        print(f"Période : 2026-12-17 au 2027-12-31 inclus")
        print(f"Anomalies détectées : {anomalies_count:,}")
        print("Chaque mesure est enregistrée dans weather_by_station et weather_by_city.")

    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()
