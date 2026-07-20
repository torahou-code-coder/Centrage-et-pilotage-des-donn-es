import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# ------------------------------------------------------------------
# 1) Remplace cette URL par le lien CSV publie de TA Google Sheet
#    (Fichier -> Partager -> Publier sur le web -> format CSV)
# ------------------------------------------------------------------
SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTOAIOFWWI2PJavBVg_4uC7GlysQmdnboNeFN-0d23sDRW_JeZR1uEQLQzkRd0cJDm08kYXrduVpnMF/pub?output=csv"

st.set_page_config(page_title="Dashboard de pilotage", layout="wide")

MONTH_ORDER = [
    "Jan-2025", "Fev-2025", "Mars-2025", "Avr-2025", "Mai-2025",
    "Juin-2025", "Juil-2025", "Aout-2025", "Sep-2025", "Oct-2025",
    "Nov-2025", "Dec-2025",
]


@st.cache_data(ttl=300)
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = [c.strip() for c in df.columns]
    return df


# ------------------------------------------------------------------
# En-tete + bouton d'actualisation
# ------------------------------------------------------------------
col_title, col_refresh = st.columns([4, 1])
with col_title:
    st.title("Dashboard de pilotage — Rentabilite par dossier")
with col_refresh:
    st.write("")
    if st.button("Actualiser les donnees", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

if SHEET_URL.startswith("COLLE_ICI"):
    st.warning(
        "Configuration requise : remplace SHEET_URL dans app.py par l'URL CSV "
        "publiee de ta Google Sheet avant de deployer."
    )
    st.stop()

try:
    df = load_data(SHEET_URL)
except Exception as e:
    st.error(f"Impossible de charger les donnees. Verifie l'URL et le format CSV.\n\nDetail : {e}")
    st.stop()

st.caption(f"Derniere actualisation : {datetime.now().strftime('%d/%m/%Y a %H:%M')}")

required_cols = ["Mois", "Client", "Dossier", "Montant facture (EUR)", "Couts (EUR)", "Marge (EUR)", "Statut"]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"Colonnes manquantes dans la source : {missing}")
    st.stop()

# ------------------------------------------------------------------
# Filtres
# ------------------------------------------------------------------
f1, f2 = st.columns(2)
with f1:
    clients_selected = st.multiselect(
        "Filtrer par client",
        options=sorted(df["Client"].unique()),
        default=sorted(df["Client"].unique()),
    )
with f2:
    statuts_selected = st.multiselect(
        "Filtrer par statut",
        options=sorted(df["Statut"].unique()),
        default=sorted(df["Statut"].unique()),
    )

df_filtered = df[df["Client"].isin(clients_selected) & df["Statut"].isin(statuts_selected)]

# ------------------------------------------------------------------
# Indicateurs cles
# ------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("CA facture", f"{df_filtered['Montant facture (EUR)'].sum():,.0f} EUR")
c2.metric("Couts totaux", f"{df_filtered['Couts (EUR)'].sum():,.0f} EUR")
c3.metric("Marge totale", f"{df_filtered['Marge (EUR)'].sum():,.0f} EUR")
nb_perte = int((df_filtered["Marge (EUR)"] < 0).sum())
c4.metric("Dossiers en perte", nb_perte)

st.divider()

# ------------------------------------------------------------------
# Graphiques
# ------------------------------------------------------------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Marge par mois")
    df_month = (
        df_filtered.groupby("Mois", as_index=False)["Marge (EUR)"].sum()
    )
    df_month["ordre"] = df_month["Mois"].apply(
        lambda m: MONTH_ORDER.index(m) if m in MONTH_ORDER else 99
    )
    df_month = df_month.sort_values("ordre")
    fig_month = px.line(df_month, x="Mois", y="Marge (EUR)", markers=True)
    st.plotly_chart(fig_month, use_container_width=True)

with col_b:
    st.subheader("Marge par client")
    df_client = (
        df_filtered.groupby("Client", as_index=False)["Marge (EUR)"]
        .sum()
        .sort_values("Marge (EUR)", ascending=False)
    )
    fig_client = px.bar(df_client, x="Client", y="Marge (EUR)")
    st.plotly_chart(fig_client, use_container_width=True)

st.subheader("Detail par dossier")
st.dataframe(
    df_filtered.sort_values("Marge (EUR)"),
    use_container_width=True,
    hide_index=True,
)
