# Contributions — Projet C (Retail et prévision des ventes)

Groupe : Noah, Lorenzo

## Jour 1 — Comprendre, explorer et préparer les données

| Personne | Étapes réalisées |
|---|---|
| Noah | 1.1.a à 1.1.e (problématique), 1.2.a à 1.2.f (qualification des données), 1.3.a à 1.3.f (exploration), 1.4.a à 1.4.e (nettoyage et séparation), 1.5.a à 1.5.e (premières régressions), questions de recul — travail dans `contributions/Noah/J1/` |
| Noah | report dans le cahier à rendre `notebooks/tp/TP_J1_C.ipynb`, Restart & Run All, fichiers `outputs/J1/` |

## Jour 2 — Entraîner, comparer et choisir des algorithmes

| Personne | Étapes réalisées |
|---|---|
| Lorenzo | 2.1.a à 2.1.d (protocole, référence naïve, métrique), 2.2.a à 2.2.c (cinq modèles), 2.3.a à 2.3.c (tableau comparatif, courbe de complexité), 2.4.a à 2.4.f (segmentation RFM + K-Means, comparaison Ward), 2.5.a et 2.5.b (interprétation, choix de la Ridge), questions de recul — travail dans `contributions/Lorenzo/J2/` |
| Lorenzo | report dans le cahier à rendre `notebooks/tp/TP_J2_C.ipynb`, Restart & Run All, fichiers `outputs/J2/` |

## Jour 3 — Évaluer, optimiser et construire un réseau de neurones

| Personne | Étapes réalisées |
|---|---|
| Lorenzo | 3.1.a à 3.1.c (validation croisée), 3.2.a à 3.2.c (optimisation de la Ridge, biais hors-échantillon), 3.3.a à 3.3.g (évaluation unique sur le test, bootstrap, courbe d'apprentissage, sauvegarde du modèle), 3.4.a à 3.4.e (MLP Keras), 3.5.a à 3.5.c (diagnostic du réseau), 3.6.a et 3.6.b (comparaison ML / DL, analyse des limites), questions de recul — travail dans `contributions/Lorenzo/J3/` |
| Lorenzo | report dans le cahier à rendre `notebooks/tp/TP_J3_C.ipynb`, Restart & Run All, `models/modele_optimise.joblib`, fichier `outputs/J3/` |
| Noah | 3.1.a à 3.6.b et questions de recul en parallèle (mêmes résultats, réalisés indépendamment) — travail dans `contributions/Noah/J3/` |
| Noah, Lorenzo | synthèse dans le cahier à rendre : base de Lorenzo, ajouts de Noah (biais et CA moyen par jour de semaine en 3.3.d, biais moyen sur le graphique des résidus en 3.3.c, histogramme bootstrap en 3.3.e, diagnostic de l'expérience 1 complété en 3.5.c, tableau ML / DL en 3.6.b), chiffres mis à jour après Restart & Run All |

## Jour 4 — Industrialiser : API, WebApp, tests et MLOps

| Personne | Étapes réalisées |
|---|---|
| Lorenzo | 4.1.a à 4.1.f (`app/train_model.py` : données, découpage du J3, pipeline complet, métriques = J3, `model.joblib` + fiche `model.json`), 4.2.a à 4.2.c (contrat Pydantic, `POST /predict`, avertissements et règle du samedi), 4.3.a et 4.3.b (codes 503 / 500, recette de l'API), 4.4.a à 4.4.d (interface Streamlit), 4.5.a à 4.5.f (10 tests, dont le bonus interface), 4.6.a (README), 4.6.b et 4.6.c (note méthodologique avec la réflexion MLOps), bonus C4.1 (`GET /model-info`) — notes dans `contributions/Lorenzo/J4/` |
