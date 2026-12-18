
import os
from pathlib import Path

import pandas as pd
from cassandra.cluster import Cluster
from dotenv import load_dotenv

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

load_dotenv()

HOSTS = [
    host.strip()
    for host in os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
]
PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "meteo_db")

CSV_PATH = Path("data/mesures_meteo.csv")

# --------------------------------------------------
# 2. Détection des anomalies
# --------------------------------------------------

def detect_anomaly(row):
    anomalies = []

    temperature = float(row.temperature)
    wind_speed = float(row.wind_speed)
    precipitation = float(row.precipitation)

    if temperature >= 40:
        anomalies.append(("High Temperature", temperature))

    if temperature <= -5:
        anomalies.append(("Low Temperature", temperature))

    if wind_speed >= 60:
        anomalies.append(("High Wind", wind_speed))

    if precipitation >= 20:
        anomalies.append(("Heavy Precipitation", precipitation))

    if not anomalies:
        return None

    anomaly_types = " + ".join(item[0] for item in anomalies)
    measured_value = anomalies[0][1]

    description = "; ".join(
        f"{name}: {value}"
        for name, value in anomalies
    )

    return anomaly_types, measured_value, description


# --------------------------------------------------
# 3. Lecture et nettoyage du CSV
# --------------------------------------------------

def load_and_clean_data():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Fichier CSV introuvable : {CSV_PATH}"
        )

    print("Lecture du fichier CSV...")

    df = pd.read_csv(CSV_PATH)

    required = [
        "station_id",
        "station_name",
        "city",
        "latitude",
        "longitude",
        "timestamp",
        "temperature",
        "humidity",
        "pressure",
        "wind_speed",
        "precipitation"
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

    print(f"Lignes initiales : {len(df)}")

    # Conversion des dates en UTC
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True
    )

    # Conversion des colonnes numériques
    numeric_columns = [
        "latitude",
        "longitude",
        "temperature",
        "humidity",
        "pressure",
        "wind_speed",
        "precipitation"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Suppression des lignes incomplètes ou invalides
    df = df.dropna(
        subset=required
    ).copy()

    # Nettoyage des identifiants et noms
    for col in ["station_id", "station_name", "city"]:
        df[col] = df[col].astype(str).str.strip()

    df = df[
        (df["station_id"] != "") &
        (df["station_name"] != "") &
        (df["city"] != "")
    ].copy()

    # Suppression des mesures en double
    df = df.drop_duplicates(
        subset=["station_id", "timestamp"]
    ).copy()

    print(f"Mesures valides après nettoyage : {len(df)}")

    return df


# --------------------------------------------------
# 4. Insertion dans Cassandra
# --------------------------------------------------

def main():

    df = load_and_clean_data()

    print("\nConnexion à Cassandra...")

    cluster = Cluster(HOSTS, port=PORT)

    try:
        session = cluster.connect(KEYSPACE)

        # Préparation des requêtes
        insert_station = session.prepare("""
            INSERT INTO stations (
                station_id,
                station_name,
                city,
                latitude,
                longitude
            )
            VALUES (?, ?, ?, ?, ?)
        """)

        insert_by_station = session.prepare("""
            INSERT INTO weather_by_station (
                station_id,
                log_date,
                timestamp,
                city,
                humidity,
                precipitation,
                pressure,
                temperature,
                wind_speed
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """)

        insert_by_city = session.prepare("""
            INSERT INTO weather_by_city (
                city,
                log_date,
                timestamp,
                humidity,
                precipitation,
                pressure,
                station_id,
                temperature,
                wind_speed
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """)

        insert_anomaly = session.prepare("""
            INSERT INTO anomalies_by_day (
                log_date,
                station_id,
                timestamp,
                anomaly_type,
                measured_value,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """)

        # ------------------------------------------
        # 4.1 Enregistrement des stations
        # ------------------------------------------

        print("\nEnregistrement des stations...")

        station_columns = [
            "station_id",
            "station_name",
            "city",
            "latitude",
            "longitude"
        ]

        stations = df[station_columns].drop_duplicates(
            subset=["station_id"]
        )

        for row in stations.itertuples(index=False, name=None):
            session.execute(
                insert_station,
                (
                    str(row[0]),
                    str(row[1]),
                    str(row[2]),
                    float(row[3]),
                    float(row[4])
                )
            )

        print(f"{len(stations)} stations enregistrées.")

        # ------------------------------------------
        # 4.2 Enregistrement des mesures
        # ------------------------------------------

        print("\nInsertion des mesures météorologiques...")

        count = 0
        anomaly_count = 0

        for row in df.itertuples(index=False):

            # Conversion du timestamp en UTC sans fuseau
            ts = row.timestamp.to_pydatetime()
            ts = ts.replace(tzinfo=None)

            # Date de partition Cassandra
            log_date = ts.date()

            station_id = str(row.station_id)
            city = str(row.city)

            temperature = float(row.temperature)
            humidity = int(row.humidity)
            pressure = float(row.pressure)
            wind_speed = float(row.wind_speed)
            precipitation = float(row.precipitation)

            # Table organisée par station et par jour
            session.execute(
                insert_by_station,
                (
                    station_id,
                    log_date,
                    ts,
                    city,
                    humidity,
                    precipitation,
                    pressure,
                    temperature,
                    wind_speed
                )
            )

            # Table organisée par ville et par jour
            session.execute(
                insert_by_city,
                (
                    city,
                    log_date,
                    ts,
                    humidity,
                    precipitation,
                    pressure,
                    station_id,
                    temperature,
                    wind_speed
                )
            )

            # Détection et enregistrement des anomalies
            anomaly = detect_anomaly(row)

            if anomaly is not None:

                anomaly_type, measured_value, description = anomaly

                session.execute(
                    insert_anomaly,
                    (
                        log_date,
                        station_id,
                        ts,
                        anomaly_type,
                        measured_value,
                        description
                    )
                )

                anomaly_count += 1

            count += 1

            if count % 5000 == 0:
                print(f"{count}/{len(df)} mesures traitées...")

        print("\nETL terminé avec succès !")
        print("--------------------------------")
        print(f"Stations enregistrées : {len(stations)}")
        print(f"Mesures traitées : {count}")
        print(f"Anomalies détectées : {anomaly_count}")
        print("--------------------------------")

    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()

