import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

def show_visual_global(data, presence_global_month, office_data, pivot_office):
    st.header("Visualisation globale")

    # --- Taux de présence global ---
    st.subheader("📈 Taux de présence global par mois (2025)")
    fig, ax = plt.subplots(figsize=(10,6))
    ax.plot(presence_global_month["MonthAbbr"], presence_global_month["PresenceRate"]*100, marker="o", linewidth=2, color="blue")
    for i, row in presence_global_month.iterrows():
        if row["PresenceRate"] > 0:
            ax.text(row["MonthAbbr"], row["PresenceRate"]*100 + 1, f"{row['PresenceRate']*100:.0f}%", 
                    ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("Taux de présence (%)")
    ax.set_xlabel("Mois")
    ax.set_ylim(0,110)
    ax.set_title("Évolution du taux de présence global par mois (2025)", fontsize=14, fontweight="bold")
    st.pyplot(fig)

    # --- Heatmap occupation bureaux ---
    st.subheader("🏢 Occupation des bureaux par mois (Heatmap)")
    if not office_data.empty:
        fig3, ax3 = plt.subplots(figsize=(12,8))
        sns.heatmap(pivot_office, annot=True, fmt=".0f", cmap="YlGnBu", 
                    cbar_kws={'label':'Nombre d\'employés'}, ax=ax3)
        ax3.set_xlabel("Mois")
        ax3.set_ylabel("Bureaux")
        ax3.set_title("Occupation des bureaux par mois (B1→B28 + METS)", fontsize=14, fontweight="bold")
        st.pyplot(fig3)
