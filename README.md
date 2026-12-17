# Kit projet C — Smart Retail & Predictive Commerce Platform

Module **Intelligence Artificielle — Machine Learning** (4 jours).

**Toutes les consignes, dans l'ordre, sont dans `TP_PROJET_C_MACHINE_LEARNING.pdf`** (installation, données,
Jour 1 à Jour 4, étapes détaillées, résultats attendus, livrables, tests, évaluation).
Le code s'écrit dans les **cahiers de TP** (`notebooks/tp/`) puis dans `app/` : chaque cellule ou `TODO`
porte le même numéro d'étape que le document de TP. Le support de cours (slides) est dans `1_COURS_SLIDES/`.

```text
4_PROJET_C_RETAIL/
├── TP_PROJET_C_MACHINE_LEARNING.pdf   ← document unique de TP (à suivre dans l'ordre)
├── requirements.txt                    ← dépendances (Python 3.11)
├── data/processed/                     ← données prêtes à l'emploi
├── data/samples/                       ← petits extraits pour tester
├── data/dictionnaires/                 ← dictionnaires de données
├── notebooks/tp/                       ← VOS CAHIERS : TP_J1_C, TP_J2_C, TP_J3_C (étapes numérotées, à rendre)
├── notebooks/cours/                    ← 01 à 10 : démonstrations du cours (à lire et exécuter, rien à rendre)
├── app/                                ← Jour 4 : squelette API FastAPI + WebApp Streamlit + tests (TODO 4.x.y)
├── models/  outputs/                   ← dossiers de travail (remplis par vos notebooks)
```

Démarrage :

```cmd
py -3.13 -m venv .venv && .venv\Scripts\activate.bat      # PowerShell : py -3.13 -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
jupyter lab                                               # lancer depuis CE dossier
```

## Livrable du Jour 1

- Cahier exécuté : `notebooks/tp/TP_J1_C.ipynb`
- Tableau qualité : `outputs/J1/tableau_qualite.csv`
- Transactions nettoyées : `outputs/J1/transactions_clean.csv` — fichier de 50 Mo **non versionné** (trop volumineux) : il est recréé en exécutant le cahier J1 (étape 1.4.e), à partir de `data/processed/projet_C/online_retail.csv` (UCI Online Retail, https://archive.ics.uci.edu/dataset/352/online+retail).

## Livrable du Jour 2

- Cahier exécuté : `notebooks/tp/TP_J2_C.ipynb`
- Tableau comparatif des modèles : `outputs/J2/tableau_comparatif.csv`
- Segments clients (RFM + K-Means, k = 4) : `outputs/J2/segments.csv`

## Livrable du Jour 3

- Cahier exécuté : `notebooks/tp/TP_J3_C.ipynb`
- Modèle optimisé (Ridge, α ≈ 34,7, repris au Jour 4) : `models/modele_optimise.joblib`
- Comparaison ML / DL : `outputs/J3/comparaison_ml_dl.csv`
