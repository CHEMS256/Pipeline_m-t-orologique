
#Pipeline météorologique

## 1. Présentation

Ce projet consiste à concevoir un pipeline d'intégration et
d'analyse de données météorologiques utilisant Python,
Pandas, Apache Cassandra, FastAPI et Streamlit.

## 2. Technologies utilisées

- Python
- Pandas
- Apache Cassandra
- FastAPI
- Uvicorn
- Streamlit
- Plotly
- Folium

## 3. Structure du projet

- data/ : données météorologiques fictives
- database/ : scripts de création Cassandra
- etl.py : traitement ETL
- api.py : API REST
- dashboard.py : tableau de bord

## 4. Installation

Créer un environnement virtuel :

```bash
python -m venv .venv
```

Activer l'environnement sous Windows :

```powershell
.venv\Scripts\activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Créer le fichier .env à partir de .env.example
et configurer la connexion Cassandra.

## 5. Initialisation de Cassandra

Démarrer Cassandra et exécuter le script
database/schema.cql avec cqlsh.

## 6. Exécution du projet

Lancer le traitement ETL :

```bash
python etl.py
```

Démarrer l'API :

```bash
uvicorn api:app --reload
```

Démarrer le dashboard dans un autre terminal :

```bash
streamlit run dashboard.py
```

## 7. Fonctionnalités

- Nettoyage et intégration des données.
- Stockage dans Cassandra.
- Consultation via API REST.
- Visualisation des mesures météorologiques.
- Détection des anomalies.
- Export des données.

## 8. Données

Le projet utilise des données météorologiques fictives
pour la démonstration.
