
# 🌦️Pipeline d'intégration et d'analyse de données météorologiques

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458)
![Cassandra](https://img.shields.io/badge/Apache%20Cassandra-NoSQL-1287B1)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)

**P28 – Pipeline météorologique** est un projet de conception et de développement d'une chaîne complète d'intégration et d'analyse de données météorologiques. Il permet de générer, nettoyer, transformer et stocker des mesures météorologiques dans une base de données NoSQL **Apache Cassandra**.

Le projet propose également une API REST développée avec **FastAPI** et un tableau de bord interactif réalisé avec **Streamlit**, permettant de consulter les mesures, visualiser les indicateurs météorologiques, afficher les stations sur une carte et détecter les anomalies.

---

## ✨ Fonctionnalités principales

- **📥 Génération des données** : création d'un jeu de données météorologiques fictives concernant plusieurs villes marocaines.
- **🔄 Pipeline ETL** :
  - Extraction des données depuis des fichiers CSV.
  - Nettoyage et validation avec Pandas.
  - Transformation des données et conversion des types.
  - Insertion des données dans Apache Cassandra.
- **🗄️ Stockage NoSQL** :
  - Gestion des stations météorologiques.
  - Stockage des mesures par station et par date.
  - Consultation des mesures par ville et par date.
  - Stockage des anomalies détectées.
- **🚀 API REST avec FastAPI** :
  - Vérification de l'état du service.
  - Consultation des stations.
  - Récupération des mesures selon une période.
  - Calcul des résumés statistiques.
- **📊 Dashboard interactif** :
  - Sélection d'une station et d'une période.
  - Affichage des indicateurs météorologiques.
  - Visualisation des graphiques.
  - Affichage géographique des stations.
  - Consultation des mesures.
  - Export des données au format CSV.
- **⚠️ Détection des anomalies** : identification et enregistrement des valeurs météorologiques inhabituelles.

---

## 🧱 Architecture technique

| Composant | Technologie | Rôle |
|---|---|---|
| Langage | Python | Développement général |
| Traitement des données | Pandas | Nettoyage et transformation |
| Base de données | Apache Cassandra | Stockage NoSQL distribué |
| Connexion Cassandra | Cassandra Python Driver | Communication avec Cassandra |
| API Backend | FastAPI | Exposition des données |
| Serveur API | Uvicorn | Exécution de l'API |
| Dashboard | Streamlit | Interface interactive |
| Graphiques | Plotly | Visualisation des données |
| Cartographie | Folium | Localisation des stations |
| Configuration | python-dotenv | Gestion des variables d'environnement |

### Architecture du pipeline

```text
       Fichiers CSV / Générateur Python
                    |
                    v
             Extraction ETL
                    |
                    v
          Nettoyage avec Pandas
                    |
                    v
          Transformation des données
                    |
                    v
             Apache Cassandra
                    |
                    v
              FastAPI REST
                    |
                    v
           Dashboard Streamlit
                    |
          +---------+---------+
          |         |         |
       Graphiques  Carte    Export CSV
```

---

## 🚀 Installation et exécution

### Prérequis

- Python 3.11 ou supérieur.
- Apache Cassandra 5.x.
- Ubuntu sous WSL ou un environnement Linux compatible.
- Git.
- Un navigateur web.

### 1. Cloner le dépôt

```bash
git clone https://github.com/VOTRE-UTILISATEUR/P28_Meteo_Pipeline.git

cd P28_Meteo_Pipeline
```

Remplacer `VOTRE-UTILISATEUR` par votre nom d'utilisateur GitHub.

### 2. Créer un environnement virtuel

```bash
python3 -m venv .venv
```

Activer l'environnement :

```bash
source .venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Créer un fichier `.env` à partir du modèle fourni :

```bash
cp .env.example .env
```

Configurer les paramètres de connexion Cassandra selon les variables utilisées dans les scripts Python.

Ne jamais publier le véritable fichier `.env` sur GitHub.

### 5. Démarrer Cassandra

Sous Ubuntu / WSL :

```bash
sudo service cassandra start
```

Vérifier le fonctionnement :

```bash
sudo service cassandra status
```

Se connecter à Cassandra :

```bash
cqlsh
```

### 6. Initialiser la base de données

Exécuter le script CQL :

```bash
cqlsh -f database/schema.cql
```

Ce script crée le keyspace `meteo_db` ainsi que les tables nécessaires au projet.

### 7. Exécuter le pipeline ETL

```bash
python etl.py
```

Le script réalise l'extraction, le nettoyage, la transformation et l'insertion des données météorologiques dans Cassandra.

**Attention :** vérifier les données déjà présentes avant de relancer l'importation.

### 8. Démarrer l'API FastAPI

Dans un terminal :

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Documentation interactive :

http://localhost:8000/docs

### 9. Démarrer le dashboard Streamlit

Dans un autre terminal :

```bash
streamlit run dashboard.py --server.headless true
```

Accéder au dashboard :

http://localhost:8501

---

## 📖 Utilisation

### 1. API REST

L'API met à disposition les routes suivantes :

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/health` | Vérification du service et de la connexion |
| GET | `/stations` | Liste des stations météorologiques |
| GET | `/mesures` | Consultation des mesures par station et période |
| GET | `/resume` | Résumé statistique des mesures |

Documentation interactive :

http://localhost:8000/docs

### 2. Dashboard météorologique

Le tableau de bord permet de :

1. Sélectionner une station météorologique.
2. Choisir une date ou une période.
3. Consulter les indicateurs météorologiques.
4. Analyser les graphiques de température, d'humidité et de pression.
5. Visualiser les stations sur une carte.
6. Consulter les mesures détaillées.
7. Exporter les résultats au format CSV.

---

## 🗄️ Modélisation de la base de données Cassandra

Le projet utilise le keyspace :

```sql
CREATE KEYSPACE meteo_db;
```

La base de données est organisée autour de quatre tables principales :

| Table | Rôle |
|---|---|
| `stations` | Informations géographiques des stations |
| `weather_by_station` | Mesures par station et par jour |
| `weather_by_city` | Mesures par ville et par jour |
| `anomalies_by_day` | Anomalies détectées et regroupées par jour |

### Organisation des clés

- `stations` : partitionnement par `station_id`.
- `weather_by_station` : partitionnement par `station_id` et `log_date`, avec `timestamp` comme clé de clustering.
- `weather_by_city` : partitionnement par `city` et `log_date`, avec `timestamp` comme clé de clustering.
- `anomalies_by_day` : partitionnement par `log_date`, avec `station_id` et `timestamp` comme clés de clustering.

Cette modélisation est conçue selon les principales requêtes de consultation du projet.

---

## 📅 Données météorologiques

Le jeu de données utilisé est fictif et généré pour les besoins du projet.

### Période couverte

Du **17 décembre 2026 au 31 décembre 2027** inclus.

### Villes représentées

Le projet comprend 15 stations situées dans les villes suivantes :

Casablanca, Rabat, Marrakech, Fès, Tanger, Agadir, Oujda, Meknès, Kénitra, Tétouan, Safi, Essaouira, Laâyoune, Errachidia et Béni Mellal.

### Variables météorologiques

- Température (°C).
- Humidité (%).
- Pression atmosphérique (hPa).
- Vitesse du vent.
- Précipitations.
- Date et heure de mesure.
- Identifiant et localisation de la station.

---

## 📊 Résultats obtenus

Le traitement ETL a permis d'obtenir les résultats suivants :

| Indicateur | Résultat |
|---|---:|
| Nombre de lignes initiales | 30 000 |
| Mesures valides après nettoyage | 29 998 |
| Lignes écartées | 2 |
| Stations enregistrées | 15 |
| Anomalies détectées | 33 |

Ces résultats correspondent à l'exécution du traitement sur le jeu de données du projet.

---

## ⚙️ Configuration et sécurité

| Fichier | Description |
|---|---|
| `.env` | Paramètres locaux de connexion et de configuration |
| `.env.example` | Modèle de configuration sans informations confidentielles |
| `.gitignore` | Exclusion des fichiers temporaires et sensibles |
| `requirements.txt` | Liste des dépendances Python |

**Bonnes pratiques :**

- Ne jamais publier les mots de passe ou secrets.
- Ne pas envoyer le dossier `.venv` sur GitHub.
- Ne pas publier les fichiers temporaires ou caches Python.
- Vérifier les paramètres de connexion avant l'exécution.

---

## 🗂️ Structure du projet

```text
P28_Meteo_Pipeline/
│
├── data/
│   └── mesures_meteo.csv
│
├── database/
│   └── schema.cql
│
├── etl.py
├── api.py
├── dashboard.py
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── ...
```

La structure exacte peut être adaptée aux noms et dossiers présents dans le dépôt.

---

## 🧪 Vérification du fonctionnement

Pour vérifier le fonctionnement global du projet :

1. Vérifier que Cassandra est démarré.
2. Vérifier l'existence du keyspace `meteo_db`.
3. Vérifier les tables et les données avec `cqlsh`.
4. Démarrer FastAPI et tester `/health`.
5. Tester la consultation des stations et des mesures.
6. Démarrer Streamlit.
7. Vérifier les filtres, graphiques, la carte et l'export CSV.

---

## 🛠️ Perspectives d'amélioration

- Intégrer une véritable API météorologique pour remplacer les données fictives.
- Automatiser la collecte des mesures.
- Ajouter des mécanismes de planification des traitements ETL.
- Améliorer les règles de détection des anomalies.
- Ajouter des tests automatisés.
- Ajouter des fonctionnalités de comparaison entre plusieurs stations.
- Mettre en place un déploiement sur serveur.

---

## 📄 Licence

Projet académique réalisé dans le cadre du module **Base de données NoSQL**.

Les conditions de réutilisation et de distribution du code sont à définir par l'auteur.

---

## ✍️ Auteur

**CHEMS EDDOHA EL OTMANI**

Projet : Conception d'un pipeline d'intégration et d'analyse de données météorologiques.

Formation : Licence d'excellence – Système d'Information et Intelligence Artificielle.

Encadrant : **Youness Khourdi**.

Année universitaire : **2026–2027**.
