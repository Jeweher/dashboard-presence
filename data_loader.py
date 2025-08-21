import pandas as pd
import os
import streamlit as st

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


def prepare_data(file_path: str):
    data, sheet_names = load_excel(file_path)

    # Nettoyage
    data = data.dropna(subset=["Status"])
    data = data[~data["Status"].isin(["Monthly Attendance", "NaN"])]
    data["Status"] = data["Status"].astype(str).str.strip()
    data["Month"] = data["Month"].astype(str).str.strip()

    # Fonctions internes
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

    # Mois abrégés
    month_abbr = {
        "January": "Jan", "February": "Feb", "March": "Mar", "April": "Apr",
        "May": "May", "June": "Jun", "July": "Jul", "August": "Aug",
        "September": "Sep", "October": "Oct", "November": "Nov", "December": "Dec"
    }
    data["MonthAbbr"] = data["Month"].map(lambda x: month_abbr.get(x, x))

    return data, sheet_names, month_abbr
