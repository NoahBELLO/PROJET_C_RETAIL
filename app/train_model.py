"""
Entraînement et sérialisation du modèle de production (Jour 4, activité 4.1).

Usage (depuis le dossier app/, environnement activé) :
    python train_model.py
Produit :
    models/model.joblib   le Pipeline COMPLET (préparation + modèle) : l'API lui donne des données BRUTES
    models/model.json     la fiche du modèle (version, données, métriques de test, seuil...)
"""
from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

from api.features import FEATS, sales_features

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [HERE, *HERE.parents] if (p / "data" / "processed").is_dir())
DATA = ROOT / "data" / "processed"
MODELS = HERE / "models"
SEED = 42
MODEL_VERSION = "1.0.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


ALPHA = 34.7          # hyperparamètre retenu au J3 (RandomizedSearchCV + TimeSeriesSplit sur le jeu de développement)
N_TEST = 60           # 60 derniers jours ouverts = test du J3


def main() -> None:
    # 4.1.a — Charger les données : pour chaque jour ouvert et complet d'indice i >= 28,
    # les 28 CA précédents (0 pour un jour fermé), la date et la cible.
    fichier = DATA / "projet_C" / "daily_sales.csv"
    ds = pd.read_csv(fichier, parse_dates=["date"])
    rev = ds["revenue"].to_numpy(dtype=float)
    lignes, dates, cibles = [], [], []
    for i in range(28, len(ds)):
        if ds.at[i, "has_sales"] == 1 and ds.at[i, "is_partial_day"] == 0:
            lignes.append(rev[i - 28:i])
            dates.append(ds.at[i, "date"])
            cibles.append(rev[i])
    X = sales_features(dates, np.array(lignes))
    y = np.array(cibles)
    dates = pd.Series(dates)
    print(f"{len(y)} jours ouverts utilisables, du {dates.iloc[0].date()} au {dates.iloc[-1].date()}")

    # 4.1.b — Même découpage qu'au J3 : développement = tout sauf les 60 derniers jours, test = les 60 derniers.
    X_dev, y_dev = X.iloc[:-N_TEST], y[:-N_TEST]
    X_test, y_test = X.iloc[-N_TEST:], y[-N_TEST:]
    print(f"développement : {len(y_dev)} jours | test : {len(y_test)} jours "
          f"({dates.iloc[-N_TEST].date()} -> {dates.iloc[-1].date()})")

    # 4.1.c — Pipeline COMPLET (standardisation + Ridge) : l'API lui donnera les variables brutes.
    # Pas de seuil pour le projet C (régression) : la seule règle de sortie est « un CA n'est jamais négatif », appliquée par l'API.
    modele = Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=ALPHA))])

    # 4.1.d — Entraîner sur le développement, évaluer UNE fois sur le test.
    modele.fit(X_dev, y_dev)
    pred = modele.predict(X_test)
    metriques = {
        "MAE": round(float(mean_absolute_error(y_test, pred)), 4),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_test, pred))), 4),
        "R2": round(float(r2_score(y_test, pred)), 4),
        "bias_mean": round(float(np.mean(pred - y_test)), 4),
        "MAE_naive_J7": round(float(mean_absolute_error(y_test, X_test["lag_7"])), 4),
    }
    print("Métriques de test (identiques au J3, étape 3.3.b) :")
    for nom, valeur in metriques.items():
        print(f"  {nom:13s} {valeur:>14,.4f}")

    # Pour la production : ré-entraîner sur TOUT l'historique, en gardant les métriques de test dans la fiche.
    modele.fit(X, y)

    # 4.1.e — Sérialiser le Pipeline et écrire la fiche du modèle.
    MODELS.mkdir(exist_ok=True)
    joblib.dump(modele, MODELS / "model.joblib", compress=3)
    fiche = {
        "model_name": "ridge_daily_revenue",
        "model_version": MODEL_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "description": "Prévision du chiffre d'affaires (£) d'un jour ouvert à partir des 28 jours précédents",
        "estimator": "Pipeline(StandardScaler, Ridge)",
        "hyperparameters": {"alpha": ALPHA},
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "random_state": SEED,
        "training_data": fichier.relative_to(ROOT).as_posix(),
        "training_data_sha256": sha256(fichier),
        "features": FEATS,
        "input": "target_date + last_28_days_revenue (CA de J-28 à J-1, 0 pour un jour fermé)",
        "n_rows_dev": int(len(y_dev)),
        "n_rows_total": int(len(y)),
        "test_period": {"start": str(dates.iloc[-N_TEST].date()), "end": str(dates.iloc[-1].date()), "n_days": N_TEST},
        "test_metrics": metriques,
        "training_period_start": str(dates.iloc[0].date()),
        "training_period_end": str(dates.iloc[-1].date()),
        "limits": [
            "Un an de données (UCI Online Retail, un site e-commerce britannique, 2010-2011) : une seule saison de Noël, absente du jeu de développement.",
            "Sous-estime les périodes de hausse : biais moyen de -10 584 £ par jour sur le test (période de Noël).",
            "Sur le test, à peine meilleur que le naïf J-7 (MAE 13 478 £ contre 13 892 £).",
            "Pas de prévision le samedi (aucune vente observée ce jour-là).",
            "Variables : CA passés et jour de la semaine seulement ; pas de stock, de promotions, de jours fériés ni de grosses commandes connues à l'avance.",
            "Les pics exceptionnels (grosses commandes de grossistes) ne sont pas prévisibles.",
        ],
    }
    (MODELS / "model.json").write_text(json.dumps(fiche, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Modèle : {(MODELS / 'model.joblib').relative_to(HERE)} | fiche : {(MODELS / 'model.json').relative_to(HERE)}")


if __name__ == "__main__":
    main()
