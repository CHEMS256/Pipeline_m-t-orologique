
import os
from datetime import date, timedelta
from fastapi import FastAPI, HTTPException
from cassandra.cluster import Cluster
from dotenv import load_dotenv

load_dotenv()

HOSTS = [
    h.strip()
    for h in os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
    if h.strip()
]
PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "meteo_db")

app = FastAPI(
    title="Meteo Data API",
    version="1.0.0",
    description="API de consultation des données météorologiques Cassandra."
)

cluster = None
session = None


@app.on_event("startup")
def connect_db():
    global cluster, session
    try:
        cluster = Cluster(HOSTS, port=PORT)
        session = cluster.connect(KEYSPACE)
    except Exception as exc:
        if cluster:
            cluster.shutdown()
        raise RuntimeError(f"Connexion Cassandra impossible : {exc}")


@app.on_event("shutdown")
def close_db():
    global cluster
    if cluster:
        cluster.shutdown()
        cluster = None


@app.get("/health")
def health():
    try:
        session.execute("SELECT now() FROM system.local")
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@app.get("/stations")
def stations():
    try:
        rows = session.execute("""
            SELECT station_id, station_name, city, latitude, longitude
            FROM stations
        """)
        return [dict(r._asdict()) for r in rows]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/mesures")
def mesures(station_id: str, debut: date, fin: date):
    if fin < debut:
        raise HTTPException(
            status_code=400,
            detail="La date de fin doit être postérieure ou égale à la date de début."
        )

    if (fin - debut).days > 366:
        raise HTTPException(
            status_code=400,
            detail="L'intervalle est limité à 366 jours."
        )

    query_mesures = session.prepare("""
        SELECT station_id, log_date, timestamp, city,
               temperature, humidity, pressure, wind_speed, precipitation
        FROM weather_by_station
        WHERE station_id = ? AND log_date = ?
    """)

    query_anomalies = session.prepare("""
        SELECT station_id, timestamp, anomaly_type,
               measured_value, description
        FROM anomalies_by_day
        WHERE log_date = ?
    """)

    results = []
    current = debut

    try:
        while current <= fin:
            anomalies = {}

            for a in session.execute(query_anomalies, (current,)):
                if a.station_id == station_id:
                    anomalies[a.timestamp.isoformat()] = a

            rows = session.execute(query_mesures, (station_id, current))

            for r in rows:
                anomaly = anomalies.get(r.timestamp.isoformat())

                results.append({
                    "station_id": r.station_id,
                    "log_date": str(r.log_date),
                    "timestamp": r.timestamp.isoformat(),
                    "city": r.city,
                    "temperature": r.temperature,
                    "humidity": r.humidity,
                    "pressure": r.pressure,
                    "wind_speed": r.wind_speed,
                    "precipitation": r.precipitation,
                    "anomalie": anomaly is not None,
                    "anomaly_type": anomaly.anomaly_type if anomaly else None,
                    "anomaly_description": anomaly.description if anomaly else None,
                    "measured_value": anomaly.measured_value if anomaly else None
                })

            current += timedelta(days=1)

        results.sort(key=lambda x: x["timestamp"])
        return results

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/resume")
def resume(station_id: str, debut: date, fin: date):
    rows = mesures(station_id, debut, fin)

    if not rows:
        return {
            "count": 0,
            "temperature_moyenne": None,
            "humidite_moyenne": None,
            "pression_moyenne": None,
            "anomalies": 0
        }

    temperatures = [
        r["temperature"] for r in rows if not r["anomalie"]
    ]

    return {
        "count": len(rows),
        "temperature_moyenne": (
            round(sum(temperatures) / len(temperatures), 2)
            if temperatures else None
        ),
        "humidite_moyenne": round(
            sum(r["humidity"] for r in rows) / len(rows), 2
        ),
        "pression_moyenne": round(
            sum(r["pressure"] for r in rows) / len(rows), 2
        ),
        "anomalies": sum(1 for r in rows if r["anomalie"])
    }
