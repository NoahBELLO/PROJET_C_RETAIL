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

st.set_page_config(page_title="Prévision des ventes", page_icon="📈")
st.title("Prévision du chiffre d'affaires d'un jour")


JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
# CA « typique » par jour de semaine, pour pré-remplir le tableau (à remplacer par les vrais chiffres)
CA_TYPE = {0: 42000.0, 1: 47000.0, 2: 51000.0, 3: 50000.0, 4: 39000.0, 5: 0.0, 6: 25000.0}


def _detail(r: requests.Response):
    try:
        return r.json().get("detail", r.text)
    except ValueError:
        return r.text


def appeler_api(methode: str, chemin: str, donnees: dict | None = None):
    """Appel HTTP avec messages d'erreur compréhensibles ; renvoie None en cas d'erreur."""
    # 4.4.c — API injoignable, 422 (champs refusés), autres codes >= 400.
    try:
        r = requests.request(methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT)
    except requests.exceptions.RequestException:
        st.error(f"API injoignable à l'adresse {API_URL}. Démarrez-la dans un autre terminal, "
                 "depuis le dossier app/ : `uvicorn api.main:app --reload`")
        return None
    if r.status_code == 422:
        details = _detail(r)
        if isinstance(details, list):
            lignes = [f"- **{'.'.join(str(x) for x in d.get('loc', [])[1:]) or 'requête'}** : {d.get('msg')}" for d in details]
            st.error("Saisie refusée par l'API (422) :\n" + "\n".join(lignes))
        else:
            st.error(f"Saisie refusée par l'API (422) : {details}")
        return None
    if r.status_code >= 400:
        st.error(f"Erreur {r.status_code} : {_detail(r)}")
        return None
    return r.json()


with st.sidebar:
    st.header("Service")
    etat = appeler_api("GET", "/health")
    if etat:
        if etat["model_loaded"]:
            st.success(f"API joignable — modèle chargé (version {etat['model_version']})")
        else:
            st.warning("API joignable mais modèle absent : lancez `python train_model.py` puis redémarrez l'API.")
    st.caption(f"Adresse de l'API : {API_URL}")

# 4.4.d — Limites du modèle, affichées en permanence.
st.info(
    "**Limites du modèle.** Entraîné sur les ventes de 2010–2011 d'un seul site e-commerce britannique "
    "(UCI Online Retail). Il ne connaît ni les stocks, ni les promotions, ni les jours fériés. "
    "Erreur moyenne sur le test ≈ 13 500 £ par jour, et il **sous-estime les périodes de forte hausse** "
    "(≈ −10 600 £ par jour avant Noël). Pas de prévision le samedi (aucune vente ce jour-là)."
)

# 4.4.a — Saisie : le jour à prévoir et le CA des 28 jours précédents.
jour = st.date_input("Jour à prévoir", value=date(2011, 12, 12), format="DD/MM/YYYY")
st.caption(f"C'est un **{JOURS[jour.weekday()]}**.")
if jour.weekday() == 5:
    st.warning("Le samedi n'est pas prévu par le modèle : l'API refusera la demande.")

st.subheader("Chiffre d'affaires des 28 jours précédents")
st.caption("Pré-rempli avec des valeurs typiques : remplacez-les par les vrais montants (0 pour un jour fermé).")
jours_passes = [jour - timedelta(days=k) for k in range(28, 0, -1)]   # J-28 ... J-1
historique = pd.DataFrame({
    "date": jours_passes,
    "jour": [JOURS[d.weekday()] for d in jours_passes],
    "CA (£)": [CA_TYPE[d.weekday()] for d in jours_passes],
})
historique = st.data_editor(
    historique,
    key=f"historique_{jour.isoformat()}",     # nouveau tableau quand la date change
    hide_index=True,
    disabled=["date", "jour"],
    column_config={"CA (£)": st.column_config.NumberColumn(min_value=0.0, step=100.0, format="%.0f")},
    width="stretch",
)
donnees = {
    "target_date": jour.isoformat(),
    "last_28_days_revenue": [float(v) for v in historique["CA (£)"].fillna(0.0)],
}

# 4.4.b — Appel de l'API et résultat lisible.
if st.button("Prédire", type="primary"):
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat:
        col1, col2 = st.columns(2)
        col1.metric(f"CA prévu le {jour:%d/%m/%Y}", f"{resultat['predicted_revenue']:,.0f} £".replace(",", " "))
        mae = resultat.get("model_mae_on_test")
        if mae is not None:
            col2.metric("Erreur moyenne du modèle (test)", f"± {mae:,.0f} £".replace(",", " "))
        for message in resultat.get("warnings", []):
            st.warning(message)
        st.caption(f"Version du modèle : {resultat['model_version']}")
