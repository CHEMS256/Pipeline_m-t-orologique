
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import folium

from datetime import date
from streamlit_folium import st_folium


# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Dashboard Météo Maroc",
    page_icon="🌤️",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

DATE_MIN = date(2026, 12, 17)
DATE_MAX = date(2027, 12, 31)


# ==================================================
# CHARGEMENT DU CSS
# ==================================================

def load_css(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )
    except FileNotFoundError:
        st.warning("Le fichier static/style.css est introuvable.")


load_css("static/style.css")


# ==================================================
# TITRE
# ==================================================

st.title("🌤️ Dashboard météorologique du Maroc")

st.caption(
    "Plateforme de visualisation et d'analyse "
    "des données météorologiques"
)


# ==================================================
# FONCTIONS API
# ==================================================

@st.cache_data(ttl=60)
def charger_stations():
    response = requests.get(
        f"{API_URL}/stations",
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def charger_mesures(station_id, selected_date):
    params = {
        "station_id": station_id,
        "debut": selected_date.isoformat(),
        "fin": selected_date.isoformat()
    }

    response = requests.get(
        f"{API_URL}/mesures",
        params=params,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def charger_resume(station_id, selected_date):
    params = {
        "station_id": station_id,
        "debut": selected_date.isoformat(),
        "fin": selected_date.isoformat()
    }

    response = requests.get(
        f"{API_URL}/resume",
        params=params,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


# ==================================================
# CONNEXION API ET STATIONS
# ==================================================

try:
    stations = charger_stations()

except requests.exceptions.RequestException as e:
    st.error(
        "Impossible de contacter l'API FastAPI. "
        "Vérifie que le serveur API est démarré."
    )
    st.code(str(e))
    st.stop()


if not stations:
    st.warning("Aucune station disponible.")
    st.stop()


# ==================================================
# BARRE LATERALE
# ==================================================

st.sidebar.title("⚙️ Filtres")

stations_dict = {
    f"{s['city']} - {s['station_id']}": s
    for s in stations
}

station_label = st.sidebar.selectbox(
    "Choisir une station",
    list(stations_dict.keys())
)

station = stations_dict[station_label]

station_id = station["station_id"]

selected_date = st.sidebar.date_input(
    "Choisir une date",
    value=DATE_MIN,
    min_value=DATE_MIN,
    max_value=DATE_MAX,
    format="DD/MM/YYYY"
)


# ==================================================
# CHARGEMENT DES DONNEES
# ==================================================

try:
    mesures = charger_mesures(
        station_id,
        selected_date
    )

    resume = charger_resume(
        station_id,
        selected_date
    )

except requests.exceptions.RequestException as e:
    st.error("Erreur lors du chargement des données.")
    st.code(str(e))
    st.stop()


# ==================================================
# PREPARATION DATAFRAME
# ==================================================

df = pd.DataFrame(mesures)

if df.empty:
    st.info(
        f"Aucune mesure disponible pour "
        f"{station['city']} le {selected_date.strftime('%d/%m/%Y')}."
    )

    st.stop()


df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)

colonnes_numeriques = [
    "temperature",
    "humidity",
    "pressure",
    "wind_speed",
    "precipitation"
]

for colonne in colonnes_numeriques:
    if colonne in df.columns:
        df[colonne] = pd.to_numeric(
            df[colonne],
            errors="coerce"
        )


df = df.dropna(subset=["timestamp"])
df = df.sort_values("timestamp")


# ==================================================
# INFORMATIONS STATION
# ==================================================

st.subheader("📍 Informations de la station")

col1, col2, col3 = st.columns(3)

col1.metric("Ville", station["city"])
col2.metric("Station", station["station_id"])
col3.metric(
    "Date sélectionnée",
    selected_date.strftime("%d/%m/%Y")
)


# ==================================================
# INDICATEURS
# ==================================================

st.subheader("📊 Indicateurs météorologiques")

def valeur_resume(cle, defaut=0):
    valeur = resume.get(cle, defaut)

    try:
        return float(valeur)
    except (ValueError, TypeError):
        return defaut


temperature_moyenne = valeur_resume("temperature_moyenne")
humidite_moyenne = valeur_resume("humidite_moyenne")
pression_moyenne = valeur_resume("pression_moyenne")
nombre_anomalies = int(valeur_resume("nombre_anomalies"))

nombre_mesures = len(df)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Nombre de mesures",
    nombre_mesures
)

c2.metric(
    "Température moyenne",
    f"{temperature_moyenne:.2f} °C"
)

c3.metric(
    "Humidité moyenne",
    f"{humidite_moyenne:.1f} %"
)

c4.metric(
    "Pression moyenne",
    f"{pression_moyenne:.2f} hPa"
)

c5.metric(
    "Anomalies",
    nombre_anomalies
)


# ==================================================
# STYLE DES GRAPHIQUES
# ==================================================

def appliquer_style_graphique(
    fig,
    type_graphique="line"
):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",

        font=dict(
            family="Arial",
            color="#172b45",
            size=13
        ),

        title_font=dict(
            color="#123b66",
            size=18
        ),

        xaxis=dict(
            title_font=dict(color="#172b45"),
            tickfont=dict(color="#172b45"),
            gridcolor="#e5edf5",
            showline=True,
            linecolor="#cbd5e1"
        ),

        yaxis=dict(
            title_font=dict(color="#172b45"),
            tickfont=dict(color="#172b45"),
            gridcolor="#e5edf5",
            showline=True,
            linecolor="#cbd5e1"
        ),

        margin=dict(
            l=40,
            r=30,
            t=60,
            b=40
        )
    )

    if type_graphique == "line":
        fig.update_traces(
            line=dict(
                color="#168aad",
                width=3
            )
        )
    else:
        fig.update_traces(
            marker=dict(
                color="#168aad"
            )
        )

    return fig


# ==================================================
# GRAPHIQUE TEMPERATURE
# ==================================================

st.subheader("🌡️ Évolution de la température")

fig_temp = px.line(
    df,
    x="timestamp",
    y="temperature",
    title="Température au cours du temps",
    labels={
        "timestamp": "Date",
        "temperature": "Température (°C)"
    }
)

fig_temp = appliquer_style_graphique(fig_temp)

st.plotly_chart(
    fig_temp,
    width="stretch"
)


# ==================================================
# GRAPHIQUES HUMIDITE ET PRESSION
# ==================================================

col1, col2 = st.columns(2)

with col1:

    fig_humidity = px.line(
        df,
        x="timestamp",
        y="humidity",
        title="Évolution de l'humidité",
        labels={
            "timestamp": "Date",
            "humidity": "Humidité (%)"
        }
    )

    fig_humidity = appliquer_style_graphique(
        fig_humidity
    )

    st.plotly_chart(
        fig_humidity,
        width="stretch"
    )


with col2:

    fig_pressure = px.line(
        df,
        x="timestamp",
        y="pressure",
        title="Évolution de la pression",
        labels={
            "timestamp": "Date",
            "pressure": "Pression (hPa)"
        }
    )

    fig_pressure = appliquer_style_graphique(
        fig_pressure
    )

    st.plotly_chart(
        fig_pressure,
        width="stretch"
    )


# ==================================================
# PRECIPITATIONS
# ==================================================

st.subheader("🌧️ Précipitations")

fig_rain = px.bar(
    df,
    x="timestamp",
    y="precipitation",
    title="Précipitations mesurées",
    labels={
        "timestamp": "Date",
        "precipitation": "Précipitations (mm)"
    }
)

fig_rain = appliquer_style_graphique(
    fig_rain,
    "bar"
)

st.plotly_chart(
    fig_rain,
    width="stretch"
)


# ==================================================
# CARTE DES STATIONS
# ==================================================

st.subheader("🗺️ Carte des stations météorologiques")

carte = folium.Map(
    location=[31.8, -6.0],
    zoom_start=5,
    tiles="OpenStreetMap",
    control_scale=True
)

for s in stations:

    folium.Marker(
        location=[
            s["latitude"],
            s["longitude"]
        ],

        popup=(
            f"<b>{s['station_name']}</b><br>"
            f"Ville : {s['city']}<br>"
            f"ID : {s['station_id']}"
        ),

        tooltip=s["city"],

        icon=folium.Icon(
            color="blue",
            icon="cloud",
            prefix="fa"
        )

    ).add_to(carte)


st_folium(
    carte,
    width=None,
    height=500,
    use_container_width=True
)


# ==================================================
# TABLEAU DES MESURES
# ==================================================

st.subheader("📋 Détail des mesures")

st.dataframe(
    df,
    width="stretch",
    hide_index=True
)


# ==================================================
# ANOMALIES
# ==================================================

st.subheader("⚠️ Anomalies détectées")

try:

    response = requests.get(
        f"{API_URL}/anomalies",
        params={
            "station_id": station_id,
            "debut": selected_date.isoformat(),
            "fin": selected_date.isoformat()
        },
        timeout=30
    )

    if response.status_code == 200:

        anomalies = response.json()

        df_anomalies = pd.DataFrame(anomalies)

        if df_anomalies.empty:
            st.success("Aucune anomalie détectée pour cette date.")
        else:
            st.dataframe(
                df_anomalies,
                width="stretch",
                hide_index=True
            )

    elif response.status_code == 404:
        st.info(
            "L'API ne propose pas encore de route "
            "pour consulter les anomalies."
        )

    else:
        st.warning(
            "Impossible de récupérer les anomalies."
        )

except requests.exceptions.RequestException:
    st.warning(
        "La consultation des anomalies est indisponible."
    )


# ==================================================
# TELECHARGEMENT CSV
# ==================================================

st.subheader("📥 Télécharger les données")

csv = df.to_csv(
    index=False,
    encoding="utf-8-sig"
)

st.download_button(
    label="Télécharger les mesures en CSV",
    data=csv,
    file_name=(
        f"meteo_{station_id}_"
        f"{selected_date.isoformat()}.csv"
    ),
    mime="text/csv"
)


# ==================================================
# PIED DE PAGE
# ==================================================

st.divider()

st.caption(
    "Pipeline d'intégration et "
    "d'analyse des données météorologiques | "
    "Python • Pandas • Cassandra • FastAPI • Streamlit"
)
