import streamlit as st
import pandas as pd
from itertools import combinations

# ================== CONFIGURATION ==================
st.set_page_config(
    page_title="Jeudi d'Échecs",
    page_icon="♟️",
    layout="wide"
)

# Mot de passe admin (CHANGE CE MOT DE PASSE !)
ADMIN_PASSWORD = "echecs2026"   # ←←← Mets ton mot de passe secret ici

# Liste des joueurs
joueurs = ["Ronel", "Abdias", "Daryl", "David", "Eslie", "Geraud", "Leonel"]

# ================== GÉNÉRATION DES MATCHS ==================
if "df_matchs" not in st.session_state:
    matchs = []
    match_id = 1
    for j1, j2 in combinations(joueurs, 2):
        matchs.append({
            "ID": match_id,
            "Joueur 1": j1,
            "Joueur 2": j2,
            "Résultat": None   # 1 = Joueur 1 gagne, 0.5 = Nulle, 0 = Joueur 2 gagne
        })
        match_id += 1
    st.session_state.df_matchs = pd.DataFrame(matchs)

df = st.session_state.df_matchs

# ================== CALCUL DU CLASSEMENT ==================
def calculer_classement(df_matchs):
    stats = {j: {"points": 0.0, "jouees": 0, "victoires": 0, "nulles": 0, "defaites": 0, "buchholz": 0.0} 
             for j in joueurs}
    
    for _, m in df_matchs.iterrows():
        if pd.isna(m["Résultat"]):
            continue
        res = float(m["Résultat"])
        j1 = m["Joueur 1"]
        j2 = m["Joueur 2"]
        
        stats[j1]["jouees"] += 1
        stats[j2]["jouees"] += 1
        
        if res == 1.0:
            stats[j1]["points"] += 1
            stats[j1]["victoires"] += 1
            stats[j2]["defaites"] += 1
        elif res == 0.5:
            stats[j1]["points"] += 0.5
            stats[j2]["points"] += 0.5
            stats[j1]["nulles"] += 1
            stats[j2]["nulles"] += 1
        else:  # 0
            stats[j2]["points"] += 1
            stats[j2]["victoires"] += 1
            stats[j1]["defaites"] += 1
    
    # Buchholz simplifié (somme des points des adversaires)
    for _, m in df_matchs.iterrows():
        if pd.isna(m["Résultat"]):
            continue
        j1 = m["Joueur 1"]
        j2 = m["Joueur 2"]
        stats[j1]["buchholz"] += stats[j2]["points"]
        stats[j2]["buchholz"] += stats[j1]["points"]
    
    # Création du DataFrame
    classement = []
    for j, s in stats.items():
        classement.append({
            "Joueur": j,
            "Parties": s["jouees"],
            "Victoires": s["victoires"],
            "Nulles": s["nulles"],
            "Défaites": s["defaites"],
            "Points": round(s["points"], 1),
            "Buchholz": round(s["buchholz"], 1)
        })
    
    df_class = pd.DataFrame(classement)
    df_class = df_class.sort_values(by=["Points", "Buchholz"], ascending=False).reset_index(drop=True)
    df_class.index = df_class.index + 1
    df_class.index.name = "Rang"
    return df_class

# ================== INTERFACE ==================
st.title("♟️ Tournoi Jeudi d'Échecs")
st.markdown("**Format** : Round-Robin • 7 joueurs • 21 matchs")

# Contrôle d'accès
password = st.text_input("🔑 Mot de passe Admin (pour modifier)", 
                        type="password", 
                        key="admin_pass")

is_admin = (password == ADMIN_PASSWORD)

if is_admin:
    st.success("✅ Mode Édition activé — Vous pouvez modifier les résultats")
else:
    st.info("👁️ Mode Lecture seule — Les autres membres ne peuvent pas modifier")

tab1, tab2 = st.tabs(["📋 Confrontations", "🏆 Classement"])

with tab1:
    st.subheader("Liste des confrontations")
    
    if is_admin:
        edited_df = st.data_editor(
            df,
            column_config={
                "ID": st.column_config.NumberColumn(disabled=True),
                "Joueur 1": st.column_config.TextColumn(disabled=True),
                "Joueur 2": st.column_config.TextColumn(disabled=True),
                "Résultat": st.column_config.SelectboxColumn(
                    "Résultat",
                    options=[None, 1.0, 0.5, 0.0],
                    help="1 = Victoire du Joueur 1 | 0.5 = Nulle | 0 = Victoire du Joueur 2"
                )
            },
            hide_index=True,
            use_container_width=True
        )
        
        if not edited_df.equals(df):
            st.session_state.df_matchs = edited_df
            st.rerun()
    else:
        display_df = df.copy()
        display_df["Résultat"] = display_df["Résultat"].map({
            1.0: "1 — Victoire Joueur 1",
            0.5: "0.5 — Nulle",
            0.0: "0 — Victoire Joueur 2",
            None: "Non joué"
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("🏆 Classement en direct")
    classement = calculer_classement(st.session_state.df_matchs)
    
    # Style podium
    def highlight_podium(row):
        if row.name == 1:
            return ['background-color: #FFD700; font-weight: bold'] * len(row)
        elif row.name == 2:
            return ['background-color: #C0C0C0; font-weight: bold'] * len(row)
        elif row.name == 3:
            return ['background-color: #CD7F32; font-weight: bold'] * len(row)
        return [''] * len(row)
    
    styled = classement.style.apply(highlight_podium, axis=1)
    st.dataframe(styled, use_container_width=True)

st.divider()
st.caption("Application Tournoi Jeudi d'Échecs — Mise à jour en temps réel")