"""
Contrat d'entrée / sortie de l'API (Pydantic) — Jour 4, activité 4.2.

La validation est faite ICI, avant toute prédiction : types, bornes, valeurs autorisées.
Une requête invalide reçoit une réponse 422 détaillée au lieu d'une prédiction absurde.
"""
from __future__ import annotations

from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator

# 4.2.a — Contrat d'entrée : types, bornes (28 valeurs exactement), montants >= 0,
#         extra="forbid" (champ inconnu refusé) et un exemple (json_schema_extra).

EXEMPLE_ENTREE = {
    "target_date": "2011-12-12",
    "last_28_days_revenue": [42000, 0, 35000, 51000, 47000, 39000, 60000] * 4,
}


class PredictionInput(BaseModel):
    """Jour à prévoir et CA des 28 jours calendaires qui le précèdent."""
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [EXEMPLE_ENTREE]})

    target_date: date = Field(description="Jour à prévoir (AAAA-MM-JJ). Le samedi est refusé (400).")
    last_28_days_revenue: list[float] = Field(
        min_length=28,
        max_length=28,
        description="CA journalier en £ de J-28 (premier) à J-1 (dernier) ; 0 pour un jour fermé.",
    )

    @field_validator("last_28_days_revenue")
    @classmethod
    def montants_positifs(cls, valeurs: list[float]) -> list[float]:
        negatifs = [i for i, v in enumerate(valeurs) if v < 0]
        if negatifs:
            raise ValueError(f"un chiffre d'affaires ne peut pas être négatif (positions {negatifs})")
        return valeurs


class PredictionOutput(BaseModel):
    """Réponse de POST /predict (fournie)."""
    target_date: date
    predicted_revenue: float
    model_mae_on_test: float | None = None
    model_version: str
    warnings: list[str] = []
