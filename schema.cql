CREATE KEYSPACE IF NOT EXISTS meteo
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

USE meteo;

CREATE TABLE IF NOT EXISTS mesures_par_station_jour (
    station_id text,
    jour date,
    mesure_ts timestamp,
    temperature double,
    humidite double,
    pression double,
    vitesse_vent double,
    precipitation double,
    anomalie boolean,
    anomalie_raison text,
    PRIMARY KEY ((station_id, jour), mesure_ts)
) WITH CLUSTERING ORDER BY (mesure_ts DESC);

CREATE TABLE IF NOT EXISTS stations (
    station_id text PRIMARY KEY,
    nom text,
    ville text,
    latitude double,
    longitude double
);
