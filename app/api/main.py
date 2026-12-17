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


DERIVE_JOURS = 90   # au-delà, la date est trop loin des données d'entraînement


# 4.3.a — Gestion des erreurs
# 422 : contrat non respecté (automatique avec Pydantic) ; 400 : règle métier ; 503 : modèle absent ; 500 : erreur interne.
def modele_disponible():
    """Renvoie le modèle chargé, ou lève une 503 s'il est absent."""
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé : lancez d'abord python train_model.py")
    return model


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
    """Erreur imprévue : la trace est journalisée côté serveur, jamais renvoyée au client."""
    log.exception("Erreur interne sur %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Erreur interne du serveur. Réessayez plus tard."})


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    modele = modele_disponible()

    # 4.2.c — Règle métier bloquante : pas de vente le samedi dans les données -> pas de prévision.
    if payload.target_date.weekday() == 5:
        raise HTTPException(status_code=400,
                            detail="Le samedi n'est pas prévu : aucune vente n'a été observée ce jour-là dans les données.")

    # 4.2.b — Mêmes variables qu'à l'entraînement, puis prédiction (un CA n'est jamais négatif).
    X = sales_features([payload.target_date], [payload.last_28_days_revenue])
    brute = float(modele.predict(X)[0])
    prevision = max(0.0, brute)

    # 4.2.c — Avertissements métier (non bloquants).
    warnings: list[str] = []
    fin = meta.get("training_period_end")
    if fin:
        ecart = (payload.target_date - pd.Timestamp(fin).date()).days
        if ecart > DERIVE_JOURS:
            warnings.append(f"Date à {ecart} jours de la fin des données d'entraînement ({fin}) : "
                            "risque de dérive, la prévision est peu fiable.")
    if brute < 0:
        warnings.append("Le modèle donnait une valeur négative : prévision ramenée à 0 £.")
    if sum(v == 0 for v in payload.last_28_days_revenue) > 8:
        warnings.append("Plus de 8 jours à 0 £ dans l'historique (fermeture inhabituelle ?) : vérifiez la saisie.")

    log.info("predict date=%s prevision=%.2f warnings=%d", payload.target_date, prevision, len(warnings))
    return PredictionOutput(
        target_date=payload.target_date,
        predicted_revenue=round(prevision, 2),
        model_mae_on_test=meta.get("test_metrics", {}).get("MAE"),
        model_version=meta.get("model_version", "inconnue"),
        warnings=warnings,
    )


# Complémentaire C4.1 — fiche du modèle
@app.get("/model-info")
def model_info() -> dict:
    """Renvoie la fiche du modèle (models/model.json) ; 503 si le modèle est absent."""
    modele_disponible()
    return meta
