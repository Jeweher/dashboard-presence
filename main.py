import pandas as pd
import streamlit as st
import os
import matplotlib.pyplot as plt
import seaborn as sns
from data_loader import prepare_data
from visual_global import show_visual_global
from visualisation_Filtre import show_visualisation_filtre

# === Logo et titre ===
st.sidebar.image("image.jpeg", use_container_width=True)
st.sidebar.markdown("## DRÄXLMAIER Dashboard")
st.set_page_config(page_title="Analyse WorkPlan 2025", layout="wide")

# === Style CSS ===
st.markdown("""
    <style>
    .custom-title {
        font-family: 'Montserrat', sans-serif;
        font-size: 50px;
        font-weight: bold;
        color: #003865;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="custom-title">📊 Suivi des présences et Occupations</div>', unsafe_allow_html=True)

# === Charger les données ===
file_path = os.path.join(os.path.dirname(__file__), "WorkPlan2025.xlsx")
data, sheet_names, month_abbr = prepare_data(file_path)

# Liste des mois
mois_order = [m.strip() for m in sheet_names]
mois_order_abbr = [month_abbr.get(m, m) for m in mois_order]

# Préparation données globales
presence_global_month = data.groupby("Month")["Present"].mean().reindex(mois_order, fill_value=0).reset_index()
presence_global_month.rename(columns={"Present":"PresenceRate"}, inplace=True)
presence_global_month["MonthAbbr"] = presence_global_month["Month"].map(lambda x: month_abbr.get(x, x))

valid_bureaux = [f"B{i}" for i in range(1,29)] + ["METS"]
office_data = data[data["Status"].isin(valid_bureaux)]
pivot_office = None
if not office_data.empty:
    office_month = office_data.groupby(["Status","Month"])["Name"].count().reset_index().rename(columns={"Name":"Occupancy"})
    pivot_office = office_month.pivot(index="Status", columns="Month", values="Occupancy").fillna(0)
    pivot_office = pivot_office.reindex(index=valid_bureaux, columns=mois_order, fill_value=0)
    pivot_office.columns = [month_abbr.get(m, m) for m in pivot_office.columns]

# === Navigation ===
if "page" not in st.session_state:
    st.session_state.page = "Visualisation globale"

if st.sidebar.button("🔵 Visualisation globale"):
    st.session_state.page = "Visualisation globale"

if st.sidebar.button("🟢 Visualisation avec filtre"):
    st.session_state.page = "Visualisation avec filtre"

page = st.session_state.page

# === Affichage ===
if page == "Visualisation globale":
    show_visual_global(data, presence_global_month, office_data, pivot_office)
elif page == "Visualisation avec filtre":
    show_visualisation_filtre(data, sheet_names, mois_order, month_abbr, valid_bureaux)




# === Conclusion Globale avec jour de la semaine ===
st.subheader("📌 Conclusion Globale")

if not office_data.empty:
    # Ajouter colonne jour de la semaine
    office_data["Date"] = pd.to_datetime(office_data["Date"], errors='coerce')
    office_data["Weekday"] = office_data["Date"].dt.day_name()  # Lundi, Mardi, ...

    # Bureau le plus utilisé
    busiest_office = office_data["Status"].value_counts().idxmax()
    busiest_office_count = office_data["Status"].value_counts().max()

    # Jour le plus fréquenté global
    busiest_day = office_data.groupby("Date")["Name"].nunique().sort_values(ascending=False).reset_index().iloc[0]

    # Jour le plus chargé pour le bureau le plus utilisé
    busiest_office_day = office_data[office_data["Status"]==busiest_office]
    busiest_office_day_count = busiest_office_day.groupby("Weekday")["Name"].count().sort_values(ascending=False).reset_index().iloc[0]

    # Mois avec meilleur taux de présence
    best_month_idx = presence_global_month["PresenceRate"].idxmax()
    best_month = presence_global_month.loc[best_month_idx, "MonthAbbr"]
    best_month_rate = presence_global_month.loc[best_month_idx, "PresenceRate"]*100

    # Taux de présence global annuel
    avg_presence = presence_global_month["PresenceRate"].mean()*100

    st.write(f"👉 Le bureau le plus fréquenté en 2025 est **{busiest_office}** avec **{busiest_office_count} utilisations**.")
    #st.write(f"👉 Le jour le plus fréquenté globalement est **{busiest_day['Date'].strftime('%A')}** avec **{busiest_day['Name']} employés présents**.")
   # st.write(f"👉 Le jour le plus chargé pour le bureau {busiest_office} est **{busiest_office_day_count['Weekday']}** avec **{busiest_office_day_count['Name']} présences**.")
    st.write(f"👉 Le mois avec le meilleur taux de présence est **{best_month}** avec **{best_month_rate:.0f}%** de présence.")
    st.write(f"👉 Le taux de présence moyen sur l'année est de **{avg_presence:.0f}%**.")
else:
    st.info("Pas de données suffisantes pour déterminer les conclusions globales.")













# --- Calcul du nombre de jours présents et taux de présence par employé ---
presence_summary = data.groupby("Name").agg(
    Present_Days=("Present", "sum"),
    Total_Days=("Date", "count")
).reset_index()
presence_summary["PresenceRate"] = (presence_summary["Present_Days"] / presence_summary["Total_Days"]) * 100

# --- Employé avec le meilleur taux de présence ---
most_present = presence_summary.sort_values(by="PresenceRate", ascending=False).iloc[0]

# --- Top 5 employés ---
top5_present = presence_summary.sort_values(by="PresenceRate", ascending=False).head(5)

# --- Bureau le plus chargé ---
valid_bureaux = [f"B{i}" for i in range(1,29)] + ["METS"]
office_data = data[data["Status"].isin(valid_bureaux)]
if not office_data.empty:
    busiest_office = office_data["Status"].value_counts().idxmax()
    # Trouver le jour de la semaine le plus chargé pour ce bureau
    office_day = office_data[office_data["Status"] == busiest_office].groupby("Date")["Name"].count().sort_values(ascending=False).reset_index().iloc[0]
    busiest_day_name = pd.to_datetime(office_day["Date"]).day_name()  # Lundi, Mardi, etc.
    busiest_day_count = office_day["Name"]

# --- Affichage conclusion ---


# Employé le plus présent
st.write(f"🧑‍💼 Employé le plus présent : **{most_present['Name']}**")
#st.write(f"👉 {most_present['Present_Days']} jours présents sur {most_present['Total_Days']} planifiés")
st.write(f"👉 Taux de présence : {most_present['PresenceRate']:.0f}%")

# Top 5 employés
st.subheader("🧑‍💼 Top 5 employés avec le meilleur taux de présence :")

for idx, row in top5_present.iterrows():
    st.write(f"{row['Name']}  - Taux : {row['PresenceRate']:.0f}%")

# Bureau et jour le plus chargé
if not office_data.empty:
    st.write(f"🏢 Bureau le plus chargé : **{busiest_office}**")
    st.write(f"👉 Jour le plus chargé pour ce bureau : **{busiest_day_name}** avec **{busiest_day_count} employés présents**")
else:
    st.info("Pas de données sur les bureaux B1→B28 ou METS.")





