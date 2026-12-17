# Projet C — Retail et prévision des ventes

Module **Intelligence Artificielle — Machine Learning** (4 jours) · Groupe : **Noah, Lorenzo** (détail par étape dans `CONTRIBUTIONS.md`).

## Objectif

Prévoir le **chiffre d'affaires (CA) d'un jour ouvert** d'un site e-commerce britannique à partir des **28 jours précédents**, pour aider le responsable des opérations à dimensionner le personnel et les livraisons. Les clients sont aussi segmentés (RFM + K-Means, J2) pour orienter les actions marketing.

Le modèle mis en service est une **régression Ridge (α ≈ 34,7)**, dans un pipeline `StandardScaler → Ridge`, choisie au J3 par validation croisée temporelle. Il est servi par une **API FastAPI** et une **interface Streamlit**.

### Performances (test : 60 derniers jours ouverts, du 30/09 au 08/12/2011, utilisé une seule fois)

| Modèle | MAE | RMSE | R² | Biais moyen (prévu − réel) |
|---|---|---|---|---|
| **Ridge optimisée** | **13 478 £** | 18 407 £ | 0,003 | −10 584 £ |
| Naïf J-7 (référence) | 13 892 £ | 18 104 £ | 0,035 | −2 424 £ |

- Validation croisée temporelle (5 plis de 30 jours) : MAE de **8 563 £**. L'intervalle de confiance bootstrap à 95 % de la MAE de test va de **10 361 à 16 799 £**.
- Détails et analyse complète : `note_methodologique.pdf`.

### Limites

- Un seul an de données (2010–2011) : l'entraînement ne contient **aucune saison de Noël**. Le modèle **sous-estime les périodes de hausse** (environ −10 600 £ par jour sur le test) et, sur le test, il fait à peine mieux que le naïf J-7.
- Pas d'informations sur les stocks, les promotions ou les jours fériés. Les pics dus aux grosses commandes de grossistes sont imprévisibles.
- Pas de prévision le samedi : aucune vente n'a lieu ce jour-là, et l'API refuse la demande (400).

## Structure du dépôt

```text
PROJET_C_RETAIL/
├── README.md                          ← ce fichier
├── CONTRIBUTIONS.md                   ← qui a fait quoi, par jour
├── note_methodologique.pdf            ← note méthodologique (J4, 4.6.b)
├── TP_PROJET_C_MACHINE_LEARNING.pdf   ← énoncé du TP
├── requirements.txt                   ← dépendances du module (notebooks)
├── data/processed/projet_C/           ← données (fournies avec le kit, voir « Données » ci-dessous)
├── notebooks/tp/                      ← cahiers exécutés TP_J1_C, TP_J2_C, TP_J3_C (livrables J1 à J3)
├── notebooks/cours/                   ← démonstrations du cours
├── outputs/J1/ J2/ J3/                ← tableaux produits par les cahiers
├── models/modele_optimise.joblib      ← modèle optimisé du J3
├── app/                               ← Jour 4 : service de prévision
│   ├── train_model.py                 ←   entraînement reproductible -> app/models/model.joblib + model.json
│   ├── api/                           ←   API FastAPI (features.py, schemas.py, main.py)
│   ├── webapp/app.py                  ←   interface Streamlit (appelle l'API)
│   ├── tests/                         ←   tests pytest (API + interface)
│   ├── exemple.json                   ←   exemple de requête
│   └── Dockerfile, docker-compose.yml ←   déploiement en conteneur (bonus)
├── preuves_J4/                        ← recette de l'API, capture /docs, sortie pytest et de l'entraînement
└── contributions/                     ← copies de travail de chaque membre, jour par jour
```

## Installation

Python 3.13 (Windows) :

```cmd
py -3.13 -m venv .venv && .venv\Scripts\activate.bat      # PowerShell : py -3.13 -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Pour les cahiers : `jupyter lab`, lancé depuis la racine du dépôt.

## Lancer le service (dans l'ordre, depuis le dossier `app/`, environnement activé)

```bash
cd app
python train_model.py                                    # 1. entraîner -> models/model.joblib + models/model.json (affiche les métriques de test)
python -c "import joblib; print(type(joblib.load('models/model.joblib')))"   # 2. vérifier le rechargement
uvicorn api.main:app --reload                            # 3. API : http://127.0.0.1:8000/docs
streamlit run webapp/app.py                              # 4. WebApp, dans un 2e terminal : http://localhost:8501
pytest -q                                                # 5. tests : 10 passed
```

En conteneur (bonus, Docker requis, après l'étape 1) : `docker compose up --build`, puis `docker compose down --rmi local`.

### Exemple de requête

Depuis `app/`, l'API étant démarrée :

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemple.json
```

`exemple.json` contient le jour à prévoir (`target_date`, ici le lundi 12/12/2011) et le CA des 28 jours précédents, de J-28 à J-1 (`last_28_days_revenue`, 0 pour un jour fermé). Réponse réelle :

```json
{"target_date":"2011-12-12","predicted_revenue":46947.26,"model_mae_on_test":13478.4305,"model_version":"1.0.0","warnings":[]}
```

Codes d'erreur : **422** si la requête ne respecte pas le contrat (pas exactement 28 valeurs, montant négatif, champ manquant ou en trop) ; **400** pour un samedi ; **503** si le modèle n'a pas été entraîné ; **500** pour une erreur interne (sans trace Python). Autres routes : `GET /health` et `GET /model-info` (fiche du modèle).

## Données

- Source : **UCI Online Retail** (https://archive.ics.uci.edu/dataset/352/online+retail, licence CC BY 4.0). Ce sont les transactions d'un site e-commerce britannique du 01/12/2010 au 09/12/2011.
- Fichiers utilisés, fournis avec le kit dans `data/processed/projet_C/` : `online_retail.csv` (transactions) et `daily_sales.csv` (CA par jour, utilisé par `app/train_model.py`). L'empreinte SHA-256 du fichier d'entraînement est notée dans `app/models/model.json`.

## Livrables par jour

### Jour 1

- Cahier exécuté : `notebooks/tp/TP_J1_C.ipynb`
- Tableau qualité : `outputs/J1/tableau_qualite.csv`
- Transactions nettoyées : `outputs/J1/transactions_clean.csv`. Ce fichier de 50 Mo n'est **pas versionné** (trop volumineux) : il est recréé en exécutant le cahier J1 (étape 1.4.e) à partir de `data/processed/projet_C/online_retail.csv`.

### Jour 2

- Cahier exécuté : `notebooks/tp/TP_J2_C.ipynb`
- Tableau comparatif des modèles : `outputs/J2/tableau_comparatif.csv`
- Segments clients (RFM + K-Means, k = 4) : `outputs/J2/segments.csv`

### Jour 3

- Cahier exécuté : `notebooks/tp/TP_J3_C.ipynb`
- Modèle optimisé (Ridge, α ≈ 34,7, repris au Jour 4) : `models/modele_optimise.joblib`
- Comparaison ML / DL : `outputs/J3/comparaison_ml_dl.csv`

### Jour 4

- Application complétée : `app/` (`train_model.py`, `api/`, `webapp/`, `tests/`)
- Fiche du modèle : `app/models/model.json` (et `app/models/model.joblib`, régénérable avec `python train_model.py`)
- Preuves : `preuves_J4/` (`recette_api.md`, `01_docs_schema.png`, `02_webapp_prediction.png`, `pytest.txt`, `train_model.txt`)
- Note méthodologique : `note_methodologique.pdf`

## Auteurs

Noah et Lorenzo — voir `CONTRIBUTIONS.md`.
