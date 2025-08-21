import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

def show_visualisation_filtre(data, sheet_names, mois_order, month_abbr, valid_bureaux):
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
