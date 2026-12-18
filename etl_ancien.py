import os
from datetime import date
import pandas as pd
from cassandra.cluster import Cluster
from dotenv import load_dotenv

load_dotenv()
HOSTS = os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "meteo")
CSV_PATH = "data/mesures_meteo.csv"

def main():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError("Fichier absent. Lancez d'abord: python generate_data.py")

    df = pd.read_csv(CSV_PATH)
    required = ["station_id", "timestamp", "temperature", "humidity",
                "pressure", "wind_speed", "precipitation"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes: {missing}")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    numeric = ["temperature", "humidity", "pressure", "wind_speed", "precipitation"]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["station_id", "timestamp"] + numeric).copy()
    df = df.drop_duplicates(subset=["station_id", "timestamp"])

    # Les bornes servent à détecter les valeurs suspectes, pas à les supprimer.
    conditions = (
        ~df["temperature"].between(-50, 60) |
        ~df["humidity"].between(0, 100) |
        ~df["pressure"].between(850, 1100) |
        ~df["wind_speed"].between(0, 250) |
        ~df["precipitation"].between(0, 500)
    )
    df["anomalie"] = conditions
    df["anomalie_raison"] = ""
    for idx in df.index[conditions]:
        reasons = []
        if not -50 <= df.at[idx, "temperature"] <= 60: reasons.append("temperature hors plage")
        if not 0 <= df.at[idx, "humidity"] <= 100: reasons.append("humidite hors plage")
        if not 850 <= df.at[idx, "pressure"] <= 1100: reasons.append("pression hors plage")
        if not 0 <= df.at[idx, "wind_speed"] <= 250: reasons.append("vent hors plage")
        if not 0 <= df.at[idx, "precipitation"] <= 500: reasons.append("precipitation hors plage")
        df.at[idx, "anomalie_raison"] = ", ".join(reasons)

    cluster = Cluster(HOSTS, port=PORT)
    session = cluster.connect(KEYSPACE)

    insert_station = session.prepare("""
        INSERT INTO stations (station_id, nom, ville, latitude, longitude)
        VALUES (?, ?, ?, ?, ?)
    """)
    insert_measure = session.prepare("""
        INSERT INTO mesures_par_station_jour
        (station_id, jour, mesure_ts, temperature, humidite, pression,
         vitesse_vent, precipitation, anomalie, anomalie_raison)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """)

    station_cols = ["station_id", "station_name", "city", "latitude", "longitude"]
    if all(c in df.columns for c in station_cols):
        for row in df[station_cols].drop_duplicates("station_id").itertuples(index=False, name=None):
            session.execute(insert_station, row)

    count = 0
    for row in df.itertuples(index=False):
        ts = row.timestamp.to_pydatetime()
        day = ts.date()
        session.execute(insert_measure, (
            str(row.station_id), day, ts, float(row.temperature), float(row.humidity),
            float(row.pressure), float(row.wind_speed), float(row.precipitation),
            bool(row.anomalie), str(row.anomalie_raison)
        ))
        count += 1

    cluster.shutdown()
    print(f"ETL terminé: {count} mesures chargées; {int(df['anomalie'].sum())} anomalies détectées.")

if __name__ == "__main__":
    main()
