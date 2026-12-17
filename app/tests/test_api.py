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


# 4.5.a — Prédiction valide : statut 200, format de la réponse, valeur >= 0, date renvoyée identique.
@avec_modele
def test_prediction_valide():
    r = client.post("/predict", json=EXEMPLE)
    assert r.status_code == 200
    corps = r.json()
    assert set(corps) == {"target_date", "predicted_revenue", "model_mae_on_test", "model_version", "warnings"}
    assert corps["target_date"] == EXEMPLE["target_date"]
    assert corps["predicted_revenue"] >= 0
    assert corps["model_mae_on_test"] > 0
    assert isinstance(corps["warnings"], list)


# 4.5.b — Valeurs hors bornes -> 422 (27 valeurs, 29 valeurs, montant négatif).
@pytest.mark.parametrize(
    "historique",
    [[40000.0] * 27, [40000.0] * 29, [40000.0] * 27 + [-1.0]],
    ids=["27_valeurs", "29_valeurs", "montant_negatif"],
)
def test_hors_bornes(historique):
    r = client.post("/predict", json={"target_date": "2011-12-12", "last_28_days_revenue": historique})
    assert r.status_code == 422


# 4.5.c — Champ obligatoire manquant -> 422 (type "missing").
@pytest.mark.parametrize("champ", ["target_date", "last_28_days_revenue"])
def test_champ_manquant(champ):
    corps = {k: v for k, v in EXEMPLE.items() if k != champ}
    r = client.post("/predict", json=corps)
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "missing"


# 4.5.d — Champ en trop -> 422 (type "extra_forbidden").
def test_champ_en_trop():
    r = client.post("/predict", json={**EXEMPLE, "revenue": 50000})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


# 4.5.e — Cohérence métier : samedi refusé (400) ; prévision jamais négative, même avec un historique à 0.
@avec_modele
def test_samedi_refuse():
    r = client.post("/predict", json={**EXEMPLE, "target_date": "2011-12-10"})
    assert r.status_code == 400
    assert "samedi" in r.json()["detail"].lower()


@avec_modele
def test_prevision_jamais_negative():
    r = client.post("/predict", json={"target_date": "2011-12-12", "last_28_days_revenue": [0.0] * 28})
    assert r.status_code == 200
    assert r.json()["predicted_revenue"] >= 0


# Compléments : avertissement de dérive, 503 sans modèle, 500 générique sans trace Python.
@avec_modele
def test_avertissement_derive():
    r = client.post("/predict", json={**EXEMPLE, "target_date": "2012-06-04"})
    assert r.status_code == 200
    assert any("dérive" in w for w in r.json()["warnings"])


def test_503_sans_modele(monkeypatch):
    import api.main as api_main
    monkeypatch.setattr(api_main, "model", None)
    r = client.post("/predict", json=EXEMPLE)
    assert r.status_code == 503


@avec_modele
def test_500_generique(monkeypatch):
    import api.main as api_main

    class ModeleCasse:
        def predict(self, X):
            raise RuntimeError("panne simulée")

    monkeypatch.setattr(api_main, "model", ModeleCasse())
    r = TestClient(app, raise_server_exceptions=False).post("/predict", json=EXEMPLE)
    assert r.status_code == 500
    assert r.json() == {"detail": "Erreur interne du serveur"}
    assert "panne" not in r.text


@avec_modele
def test_model_info():
    r = client.get("/model-info")
    assert r.status_code == 200
    assert r.json()["test_metrics"]["MAE"] > 0
