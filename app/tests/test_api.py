"""
Tests automatisés de l'API — Jour 4, activité 4.5.

Lancement (depuis app/, après python train_model.py) :
    pytest -q
TestClient appelle l'API sans lancer de serveur.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app, model

client = TestClient(app)
avec_modele = pytest.mark.skipif(model is None, reason="modèle absent : lancez python train_model.py")

EXEMPLE = {"target_date": "2011-12-12", "last_28_days_revenue": [42000, 0, 35000, 51000, 47000, 39000, 60000] * 4}


def test_health():
    """Fourni."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# 4.5.a — Prédiction valide : statut 200, format de la réponse, bornes de la valeur prédite.
@avec_modele
def test_prediction_valide():
    r = client.post("/predict", json=EXEMPLE)
    assert r.status_code == 200
    corps = r.json()
    assert set(corps) >= {"target_date", "predicted_revenue", "model_mae_on_test", "model_version", "warnings"}
    assert corps["target_date"] == EXEMPLE["target_date"]
    assert corps["predicted_revenue"] >= 0
    assert corps["model_mae_on_test"] > 0
    assert isinstance(corps["warnings"], list)


# 4.5.b — Valeurs hors bornes -> 422.
@pytest.mark.parametrize("historique", [
    [40000.0] * 27,                      # 27 valeurs au lieu de 28
    [40000.0] * 29,                      # 29 valeurs
    [40000.0] * 27 + [-500.0],           # montant négatif
], ids=["27_valeurs", "29_valeurs", "montant_negatif"])
def test_valeur_hors_bornes(historique):
    r = client.post("/predict", json={"target_date": "2011-12-12", "last_28_days_revenue": historique})
    assert r.status_code == 422


# 4.5.c — Champ obligatoire manquant -> 422.
def test_champ_manquant():
    r = client.post("/predict", json={"target_date": "2011-12-12"})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "missing"


# 4.5.d — Champ en trop -> 422.
def test_champ_en_trop():
    r = client.post("/predict", json={**EXEMPLE, "revenue": 50000})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


# 4.5.e — Cohérence métier : le samedi est refusé (400) ; une prévision n'est jamais négative.
@avec_modele
def test_samedi_refuse():
    r = client.post("/predict", json={**EXEMPLE, "target_date": "2011-12-10"})   # samedi
    assert r.status_code == 400


@avec_modele
def test_prevision_jamais_negative():
    r = client.post("/predict", json={"target_date": "2011-12-12", "last_28_days_revenue": [0.0] * 28})
    assert r.status_code == 200
    assert r.json()["predicted_revenue"] >= 0
