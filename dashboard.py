import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import seaborn as sns










# === Logo et titre dans la sidebar ===
st.sidebar.image("image.jpeg", use_container_width=True)
st.sidebar.markdown("## DRÄXLMAIER Dashboard")


st.set_page_config(page_title="Analyse WorkPlan 2025", layout="wide")


# === Personnalisation du titre avec police sans icône ===
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600&display=swap');

    .custom-title {
        font-family: 'Montserrat', sans-serif;
        font-size: 50px;
        font-weight: bold;
        color: #003865;  /* Bleu officiel DRÄXLMAIER */
    }
    </style>
""", unsafe_allow_html=True)

st.markdown(
    """
    <div class="custom-title">
        📊 Suivi des présences et Occupations
    </div>
    """,
    unsafe_allow_html=True
)










# === Fonction pour charger le fichier Excel avec cache ===
@st.cache_data
def load_excel(file_path: str):
    try:
        xls = pd.ExcelFile(file_path)
    except Exception as e:
        st.error(f"Impossible de lire le fichier Excel: {e}")
        st.stop()

    all_data = []
    for sheet in xls.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet, header=2)
        header_row = df.iloc[0].tolist()
        new_columns = [str(header_row[i]).strip() if pd.notna(header_row[i]) else col for i, col in enumerate(df.columns)]
        df.columns = new_columns
        df = df.reset_index(drop=True)
        df = df.applymap(lambda x: str(x).strip() if pd.notna(x) else x)
        if "Name" in df.columns:
            df_long = df.melt(
                id_vars=["ID", "Name", "Monthly Attendance"],
                var_name="Date",
                value_name="Status"
            )
            df_long["Month"] = sheet.strip()
            all_data.append(df_long)

    return pd.concat(all_data, ignore_index=True), xls.sheet_names

file_path = os.path.join(os.path.dirname(__file__), "WorkPlan2025.xlsx")
data, sheet_names = load_excel(file_path)

# === Nettoyage ===
data = data.dropna(subset=["Status"])
data = data[~data["Status"].isin(["Monthly Attendance", "NaN"])]
data["Status"] = data["Status"].astype(str).str.strip()
data["Month"] = data["Month"].astype(str).str.strip()
# --- Fonctions ---
def is_present(x):
    x = str(x).strip()
    if x.startswith("B") or x == "HO":  
        return 1
    elif x == "V":
        return 0
    else:
        return 0

def status_type(x):
    x = str(x).strip()
    if x.startswith("B"):
        return "Présentiel"
    elif x == "HO":
        return "Home Office"
    elif x == "V":
        return "Vacances"
    elif x == "METS":
        return "Autre Local"
    else:
        return "Autre"

data["Present"] = data["Status"].apply(is_present)
data["Type"] = data["Status"].apply(status_type)

# --- Abréviations des mois ---
month_abbr = {
    "January": "Jan", "February": "Feb", "March": "Mar", "April": "Apr",
    "May": "May", "June": "Jun", "July": "Jul", "August": "Aug",
    "September": "Sep", "October": "Oct", "November": "Nov", "December": "Dec"
}
data["MonthAbbr"] = data["Month"].map(lambda x: month_abbr.get(x, x))

# --- Filtres 
#st.sidebar.header("🔎 Filtres")
#selected_emp = st.sidebar.multiselect("Choisir employé(s)", options=data["Name"].unique())
#selected_months = st.sidebar.multiselect("Choisir mois", options=xls.sheet_names)
#selected_months = [m.strip() for m in selected_months]



# --- Liste des mois dans l'ordre ---
mois_order = [m.strip() for m in sheet_names]
mois_order_abbr = [month_abbr.get(m, m) for m in mois_order]

# --- Préparer les données pour visualisations ---
presence_global_month = data.groupby("Month")["Present"].mean().reindex(mois_order, fill_value=0).reset_index()
presence_global_month.rename(columns={"Present":"PresenceRate"}, inplace=True)
presence_global_month["MonthAbbr"] = presence_global_month["Month"].map(lambda x: month_abbr.get(x, x))


valid_bureaux = [f"B{i}" for i in range(1,29)] + ["METS"]
office_data = data[data["Status"].isin(valid_bureaux)]
if not office_data.empty:
    office_month = office_data.groupby(["Status","Month"])["Name"].count().reset_index().rename(columns={"Name":"Occupancy"})
    pivot_office = office_month.pivot(index="Status", columns="Month", values="Occupancy").fillna(0)
    pivot_office = pivot_office.reindex(index=valid_bureaux, columns=mois_order, fill_value=0)
    pivot_office.columns = [month_abbr.get(m, m) for m in pivot_office.columns]





# --- Initialiser la variable de navigation dans session_state ---
if "page" not in st.session_state:
    st.session_state.page = "Visualisation globale"

# --- Sidebar ---
st.sidebar.markdown("")

if st.sidebar.button("🔵 Visualisation globale"):
    st.session_state.page = "Visualisation globale"

if st.sidebar.button("🟢 Visualisation avec filtre"):
    st.session_state.page = "Visualisation avec filtre"

# --- Récupérer la page actuelle ---
page = st.session_state.page


# --- Contenu en fonction du choix ---
if page == "Visualisation globale":
    st.header("Visualisation globale")
    
    # Taux de présence global
    st.subheader("📈 Taux de présence global par mois (2025)")
    fig, ax = plt.subplots(figsize=(10,6))
    ax.plot(presence_global_month["MonthAbbr"], presence_global_month["PresenceRate"]*100, marker="o", linewidth=2, color="blue")
    for i, row in presence_global_month.iterrows():
        if row["PresenceRate"] > 0:
            ax.text(row["MonthAbbr"], row["PresenceRate"]*100 + 1, f"{row['PresenceRate']*100:.0f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("Taux de présence (%)")
    ax.set_xlabel("Mois")
    ax.set_ylim(0,110)
    ax.set_title("Évolution du taux de présence global par mois (2025)", fontsize=14, fontweight="bold")
    st.pyplot(fig)

    # Heatmap occupation bureaux
    st.subheader("🏢 Occupation des bureaux par mois (Heatmap)")
    if not office_data.empty:
        fig3, ax3 = plt.subplots(figsize=(12,8))
        sns.heatmap(pivot_office, annot=True, fmt=".0f", cmap="YlGnBu", cbar_kws={'label':'Nombre d\'employés'}, ax=ax3)
        ax3.set_xlabel("Mois")
        ax3.set_ylabel("Bureaux")
        ax3.set_title("Occupation des bureaux par mois (B1→B28 + METS)", fontsize=14, fontweight="bold")
        st.pyplot(fig3)

elif page == "Visualisation avec filtre":
    st.header(" Visualisation avec filtre")

    # --- Filtres déplacés dans l'onglet ---
    st.subheader("🔎 Filtres")
    selected_emp = st.multiselect("Choisir employé(s)", options=data["Name"].unique())
    selected_months = st.multiselect("Choisir mois", options=sheet_names)
    selected_months = [m.strip() for m in selected_months]

    # Appliquer les filtres
    filtered_data = data.copy()
    if selected_emp:
        filtered_data = filtered_data[filtered_data["Name"].isin(selected_emp)]
    if selected_months:
        filtered_data = filtered_data[filtered_data["Month"].isin(selected_months)]

    # Préparer les données filtrées pour graphiques
    if not filtered_data.empty:
        presence_filtered = filtered_data.groupby("Month")["Present"].mean().reindex(mois_order, fill_value=0).reset_index()
        presence_filtered.rename(columns={"Present":"PresenceRate"}, inplace=True)
        presence_filtered["MonthAbbr"] = presence_filtered["Month"].map(lambda x: month_abbr.get(x, x))

    # --- Taux de présence filtré ---
    st.subheader("📊 Taux de présence selon vos filtres")
    if not filtered_data.empty:
        fig3, ax3 = plt.subplots(figsize=(10,6))
        ax3.bar(presence_filtered["MonthAbbr"], presence_filtered["PresenceRate"]*100, color="#00A3E0")
        for bar in ax3.patches:
            height = bar.get_height()
            if height > 0:
                ax3.text(bar.get_x() + bar.get_width()/2, height + 1, f"{height:.0f}%", ha="center", va="bottom", fontsize=9)
        ax3.set_ylabel("Taux de présence (%)")
        ax3.set_xlabel("Mois")
        ax3.set_title("Taux de présence (filtré)", fontsize=14, fontweight="bold")
        st.pyplot(fig3)
    else:
        st.info("Aucune donnée avec ce filtre.")

    # --- Répartition par employé ---
    st.subheader("🧑‍💼 Répartition de l'occupation par employé et mois")
    if selected_emp and selected_months:
        emp_data = filtered_data[(filtered_data["Name"].isin(selected_emp)) & (filtered_data["Month"].isin(selected_months)) & (filtered_data["Status"].isin(valid_bureaux))]
        if not emp_data.empty:
            emp_summary = emp_data["Status"].value_counts(normalize=True).reindex(valid_bureaux, fill_value=0)*100
            emp_summary_nonzero = emp_summary[emp_summary>0]
            fig4, ax4 = plt.subplots(figsize=(8,8))
            ax4.pie(emp_summary_nonzero, labels=emp_summary_nonzero.index, autopct="%1.0f%%", startangle=90, colors=sns.color_palette("tab20"))
            ax4.set_title(f"Répartition du temps de {selected_emp[0]} en {month_abbr.get(selected_months[0], selected_months[0])}", fontsize=14, fontweight="bold")
            st.pyplot(fig4)
        else:
            st.info("Pas de données pour cet employé et ce mois.")
    else:
        st.info("Veuillez sélectionner au moins un employé et un mois.")

    # --- Heatmap mensuelle par employé ---
    st.subheader("🧑‍💼 Occupation mensuelle par employé (Heatmap)")
    if selected_emp:
        emp_name = selected_emp[0]
        emp_data = filtered_data[(filtered_data["Name"]==emp_name) & (filtered_data["Status"].isin(valid_bureaux))]
        if not emp_data.empty:
            emp_heatmap = emp_data.groupby(["Status","Month"])["Date"].count().reset_index()
            emp_heatmap = emp_heatmap.pivot(index="Status", columns="Month", values="Date").fillna(0)
            emp_heatmap = emp_heatmap.reindex(index=valid_bureaux, columns=mois_order, fill_value=0)
            emp_heatmap.columns = [month_abbr.get(m, m) for m in emp_heatmap.columns]

            fig5, ax5 = plt.subplots(figsize=(12,8))
            sns.heatmap(emp_heatmap, annot=True, fmt=".0f", cmap="YlOrRd", cbar_kws={'label':'Nombre de jours présents'}, ax=ax5)
            ax5.set_xlabel("Mois")
            ax5.set_ylabel("Bureaux")
            ax5.set_title(f"Occupation mensuelle de {emp_name} (B1→B28 + METS)", fontsize=14, fontweight="bold")
            st.pyplot(fig5)
        else:
            st.info(f"Aucune donnée pour l'employé {emp_name}.")
    else:
        st.info("Veuillez sélectionner au moins un employé pour afficher la heatmap.")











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





