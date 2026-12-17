"""
API REST de prédiction — Jour 4, activités 4.2 et 4.3.

Lancement (depuis le dossier app/, après python train_model.py) :
    uvicorn api.main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .features import sales_features
from .schemas import PredictionInput, PredictionOutput

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "model.joblib"
META_PATH = BASE / "models" / "model.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s")
log = logging.getLogger("api")

app = FastAPI(title="API — prévision du chiffre d'affaires journalier (projet C)", version="1.0.0")

# Le modèle est chargé UNE fois au démarrage ; s'il est absent, l'API démarre quand même (/health le signale).
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
meta = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {"model_version": "absent"}


@app.get("/health")
def health() -> dict:
    """Fourni : état du service."""
    return {"status": "ok", "model_loaded": model is not None, "model_version": meta.get("model_version")}


HORIZON_DERIVE_JOURS = 90
SAMEDI = 5


# 4.3.a — Gestion des erreurs : 503 si le modèle est absent, 400 pour une règle métier (dans predict),
#         gestionnaire global qui renvoie un 500 générique et journalise la trace côté serveur.
def modele_disponible() -> None:
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé : lancez d'abord python train_model.py")


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
    log.exception("Erreur non gérée sur %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Erreur interne du serveur"})


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    modele_disponible()

    # 4.2.c — Règle métier bloquante : aucune vente n'est jamais observée le samedi.
    if payload.target_date.weekday() == SAMEDI:
        raise HTTPException(
            status_code=400,
            detail="Le samedi n'est pas prévisible : aucune vente n'a été observée ce jour-là (boutique fermée).",
        )

    # 4.2.b — Construire l'entrée du modèle avec le module partagé, prédire, borner à 0.
    X = sales_features([payload.target_date], [payload.last_28_days_revenue])
    prevision = max(0.0, float(model.predict(X)[0]))      # un CA n'est jamais négatif

    # 4.2.c — Avertissements métier (non bloquants).
    warnings: list[str] = []
    fin = meta.get("training_period_end")
    if fin:
        ecart = (payload.target_date - pd.Timestamp(fin).date()).days
        if ecart > HORIZON_DERIVE_JOURS:
            warnings.append(
                f"Date à {ecart} jours de la fin de l'entraînement ({fin}) : risque de dérive, "
                "la prévision est moins fiable."
            )
    if payload.target_date.weekday() == 6:
        warnings.append("Dimanche : CA habituellement le plus faible des jours ouverts (environ 16 000 £ en moyenne en 2011).")
    if sum(v == 0 for v in payload.last_28_days_revenue) > 8:
        warnings.append("Plus de 8 jours à 0 sur les 28 derniers : historique inhabituel (fermeture prolongée ?).")
    if prevision == 0.0:
        warnings.append("Le modèle prévoyait un CA négatif : la prévision a été ramenée à 0.")

    mae = meta.get("test_metrics", {}).get("MAE")
    log.info("prediction date=%s prevision=%.2f", payload.target_date, prevision)
    return PredictionOutput(
        target_date=payload.target_date,
        predicted_revenue=round(prevision, 2),
        model_mae_on_test=mae,
        model_version=meta.get("model_version", "inconnue"),
        warnings=warnings,
    )


# Complémentaire C4.1 — fiche du modèle
@app.get("/model-info")
def model_info() -> dict:
    """Renvoie la fiche models/model.json (503 si le modèle est absent)."""
    modele_disponible()
    return meta
