"""
Interface Streamlit — Jour 4, activité 4.4.

L'interface NE charge PAS le modèle : elle APPELLE l'API (séparation front / back).
Lancement (depuis app/, l'API étant démarrée dans un autre terminal) :
    streamlit run webapp/app.py
Variable d'environnement : API_URL (défaut http://127.0.0.1:8000)
"""
from __future__ import annotations

import os
from datetime import date, timedelta

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
# CA moyen observé par jour de semaine en 2011 (jours ouverts complets), pour pré-remplir le tableau.
CA_TYPE = {0: 35300.0, 1: 36800.0, 2: 33300.0, 3: 39800.0, 4: 29600.0, 5: 0.0, 6: 15800.0}

st.set_page_config(page_title="Prévision des ventes", page_icon="📈")
st.title("Prévision du chiffre d'affaires d'un jour")


def appeler_api(methode: str, chemin: str, donnees: dict | None = None):
    """Appel HTTP avec messages d'erreur compréhensibles ; renvoie None en cas d'échec."""
    # 4.4.c — API injoignable, 422 (champs refusés), autres codes >= 400.
    try:
        r = requests.request(methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT)
    except requests.exceptions.RequestException:
        st.error(
            f"API injoignable à l'adresse {API_URL}. Lancez-la dans un autre terminal, depuis le dossier app/ : "
            "`uvicorn api.main:app --reload`"
        )
        return None
    if r.status_code == 422:
        st.error("Données refusées par l'API (contrat d'entrée non respecté) :")
        for err in r.json().get("detail", []):
            champ = " → ".join(str(x) for x in err.get("loc", [])[1:]) or "requête"
            st.markdown(f"- **{champ}** : {err.get('msg')}")
        return None
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        st.error(f"Erreur {r.status_code} : {detail}")
        return None
    return r.json()


with st.sidebar:
    st.header("Service")
    etat = appeler_api("GET", "/health")
    if etat:
        st.success(f"API joignable — modèle chargé : {etat['model_loaded']} (version {etat['model_version']})")
    st.caption(f"Adresse de l'API : {API_URL}")

# 4.4.d — Limites du modèle, affichées en permanence.
st.info(
    "**Limites du modèle.** Entraîné sur les ventes d'un seul détaillant en ligne britannique entre "
    "décembre 2010 et décembre 2011 ; aucune donnée de stock, de prix ni de promotion. Erreur moyenne "
    "sur la période de test : environ 13 500 £, avec une tendance à sous-estimer le pic de fin d'année. "
    "Le samedi (boutique fermée) n'est pas prévisible."
)

# 4.4.a — Widgets de saisie : jour à prévoir et CA des 28 jours précédents.
jour = st.date_input("Jour à prévoir", value=date(2011, 12, 12), format="DD/MM/YYYY")
if jour.weekday() == 5:
    st.warning("Ce jour est un samedi : l'API refusera la prévision (aucune vente observée le samedi).")

st.subheader("Chiffre d'affaires des 28 jours précédents")
st.caption("Pré-rempli avec le CA moyen de chaque jour de semaine en 2011 (0 le samedi). Modifiez les montants si besoin.")
jours_avant = [jour - timedelta(days=k) for k in range(28, 0, -1)]      # J-28 ... J-1
historique = pd.DataFrame({
    "date": jours_avant,
    "jour": [JOURS[d.weekday()] for d in jours_avant],
    "CA (£)": [CA_TYPE[d.weekday()] for d in jours_avant],
})
historique = st.data_editor(
    historique,
    hide_index=True,
    disabled=["date", "jour"],
    column_config={"CA (£)": st.column_config.NumberColumn(min_value=0.0, step=100.0, format="%.0f")},
    key=f"historique_{jour.isoformat()}",
)
donnees = {
    "target_date": jour.isoformat(),
    "last_28_days_revenue": [float(v) if pd.notna(v) else 0.0 for v in historique["CA (£)"]],
}

# 4.4.b — Au clic, appel de POST /predict et affichage lisible du résultat.
if st.button("Prédire", type="primary"):
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat:
        nom_jour = JOURS[jour.weekday()]
        col1, col2 = st.columns(2)
        col1.metric(f"CA prévu le {nom_jour} {jour:%d/%m/%Y}", f"{resultat['predicted_revenue']:,.0f} £".replace(",", " "))
        if resultat.get("model_mae_on_test") is not None:
            col2.metric("Erreur moyenne du modèle (MAE test)", f"± {resultat['model_mae_on_test']:,.0f} £".replace(",", " "))
        for w in resultat.get("warnings", []):
            st.warning(w)
        st.caption(f"Version du modèle : {resultat['model_version']}")
