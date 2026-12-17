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


def main() -> None:
    # 4.1.a — Charger les données du projet avec un chemin relatif à DATA.
    fichier = DATA / "projet_C" / "daily_sales.csv"
    ds = pd.read_csv(fichier, parse_dates=["date"])
    rev = ds["revenue"].to_numpy(dtype=float)
    # Série calendaire complète (un jour fermé vaut 0) : les 28 cases précédant le jour i sont J-28 ... J-1.
    assert (ds["date"].diff().dropna() == pd.Timedelta(days=1)).all(), "série journalière incomplète"
    lignes, dates, cibles = [], [], []
    for i in range(28, len(ds)):
        if ds.at[i, "has_sales"] == 1 and ds.at[i, "is_partial_day"] == 0:   # jours ouverts et complets
            lignes.append(rev[i - 28:i])
            dates.append(ds.at[i, "date"])
            cibles.append(rev[i])
    X = sales_features(dates, np.array(lignes))
    y = np.array(cibles)
    dates = pd.Series(dates)
    print(f"{len(X)} jours exploitables ({dates.min().date()} -> {dates.max().date()}), {X.shape[1]} variables")

    # 4.1.b — Reproduire EXACTEMENT le découpage du J3 : test = les 60 derniers jours, développement = le reste.
    X_dev, y_dev = X.iloc[:-60], y[:-60]
    X_test, y_test = X.iloc[-60:], y[-60:]
    print(f"développement : {dates.iloc[0].date()} -> {dates.iloc[-61].date()} ({len(X_dev)} jours)")
    print(f"test          : {dates.iloc[-60].date()} -> {dates.iloc[-1].date()} ({len(X_test)} jours)")

    # 4.1.c — Pipeline COMPLET (mise à l'échelle + Ridge optimisée du J3, alpha = 34,7).
    # Pas de seuil à choisir : c'est une régression (le seul post-traitement, max(0, .), est fait par l'API).
    alpha = 34.7
    modele = Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=alpha))])

    # 4.1.d — Entraîner sur le développement, évaluer UNE fois sur le test.
    modele.fit(X_dev, y_dev)
    pred = modele.predict(X_test)
    naif = X_test["lag_7"].to_numpy()          # référence naïve J-7, comme aux J2-J3
    metriques = {
        "MAE": round(float(mean_absolute_error(y_test, pred)), 4),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_test, pred))), 4),
        "R2": round(float(r2_score(y_test, pred)), 4),
        "biais_moyen": round(float(np.mean(pred - y_test)), 4),
        "MAE_naif_J7": round(float(mean_absolute_error(y_test, naif)), 4),
    }
    print("Métriques de test (identiques au cahier J3, étape 3.3.b) :")
    for k, v in metriques.items():
        print(f"  {k:12s} {v:>12,.4f}")

    # Production : ré-entraînement sur TOUT l'historique ; les métriques de test restent celles ci-dessus.
    modele.fit(X, y)

    # 4.1.e — Sérialiser le Pipeline et écrire la fiche du modèle.
    MODELS.mkdir(exist_ok=True)
    joblib.dump(modele, MODELS / "model.joblib", compress=3)
    fiche = {
        "model_name": "ridge_ca_journalier",
        "model_version": MODEL_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "description": "Prévision du chiffre d'affaires d'un jour (£) à partir des 28 jours calendaires précédents",
        "algorithm": f"Pipeline(StandardScaler, Ridge(alpha={alpha}))",
        "hyperparameters": {"alpha": alpha},
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "random_state": SEED,
        "training_data": fichier.relative_to(ROOT).as_posix(),
        "training_data_sha256": sha256(fichier),
        "features": FEATS,
        "input": {
            "target_date": "date du jour à prévoir (AAAA-MM-JJ)",
            "last_28_days_revenue": "28 montants >= 0 en £, de J-28 à J-1 (0 pour un jour fermé)",
        },
        "target": "revenue (CA journalier, £)",
        "test_period": {"start": str(dates.iloc[-60].date()), "end": str(dates.iloc[-1].date()), "n_days": 60},
        "test_metrics": metriques,
        "training_period_start": str(dates.iloc[0].date()),
        "training_period_end": str(dates.iloc[-1].date()),
        "n_training_days": int(len(X)),
        "limits": [
            "Entraîné sur un seul détaillant en ligne britannique, déc. 2010 - déc. 2011 (UCI Online Retail).",
            "Aucune donnée de stock, de prix, de promotion ni de calendrier des fêtes.",
            "Samedi : aucune vente observée, la prévision est refusée (400).",
            "Erreur moyenne de test d'environ 13 500 £ : à peine meilleure que le naïf J-7 sur la période de Noël.",
            "Biais négatif en fin d'année (sous-estimation du pic de novembre).",
            "Au-delà de 90 jours après la fin de l'entraînement : risque de dérive.",
        ],
    }
    (MODELS / "model.json").write_text(json.dumps(fiche, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Modèle  -> {(MODELS / 'model.joblib').relative_to(HERE)}")
    print(f"Fiche   -> {(MODELS / 'model.json').relative_to(HERE)}")


if __name__ == "__main__":
    main()
