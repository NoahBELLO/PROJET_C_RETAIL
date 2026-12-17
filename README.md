# Projet C — Smart Retail & Predictive Commerce Platform

Module **Intelligence Artificielle — Machine Learning** (4 jours) — groupe Noah BELLO, Lorenzo.

## Objectif

Prévoir le **chiffre d'affaires (CA) d'une journée** d'un détaillant en ligne britannique à partir des ventes des
28 jours précédents, pour aider le responsable des opérations à dimensionner le personnel et la préparation des
commandes. Le projet couvre tout le cycle : exploration et préparation des données (J1), comparaison d'algorithmes
et segmentation des clients (J2), évaluation, optimisation et réseau de neurones (J3), puis mise en service du
modèle sous forme d'API REST, d'interface web et de tests automatisés (J4).

**Limites à connaître** : un seul détaillant, une seule année (déc. 2010 → déc. 2011), aucune donnée de stock, de
prix ou de promotion ; le modèle se trompe en moyenne de **≈ 13 500 £ par jour** sur la période de Noël et
**sous-estime** les gros jours ; le samedi (aucune vente) n'est pas prévu. Voir `note_methodologique.pdf`.

## Structure du dépôt

```text
PROJET_C_RETAIL/
├── README.md                       ← ce fichier
├── CONTRIBUTIONS.md                ← qui a fait quoi, par jour
├── note_methodologique.pdf         ← note de 4 à 6 pages (J1 → J4, MLOps)
├── TP_PROJET_C_MACHINE_LEARNING.pdf← sujet du TP
├── requirements.txt                ← dépendances (Python 3.11 ou 3.12)
├── data/                           ← données (NON versionnées, voir ci-dessous)
├── notebooks/tp/                   ← cahiers exécutés TP_J1_C, TP_J2_C, TP_J3_C (livrables J1 à J3)
├── notebooks/cours/                ← démonstrations du cours (01 à 10)
├── outputs/J1/ J2/ J3/             ← tableaux produits par les cahiers
├── models/modele_optimise.joblib   ← modèle optimisé du J3
├── app/                            ← Jour 4 : service de prévision
│   ├── train_model.py              ←   entraîne et sérialise le Pipeline -> app/models/model.joblib + model.json
│   ├── api/                        ←   API FastAPI (schemas.py = contrat, main.py = /predict, features.py partagé)
│   ├── webapp/app.py               ←   interface Streamlit (appelle l'API)
│   ├── tests/                      ←   tests pytest de l'API et de l'interface
│   ├── exemple.json                ←   requête d'exemple pour curl
│   └── Dockerfile, docker-compose.yml
├── preuves_J4/                     ← captures commentées de la recette, sortie pytest
└── contributions/                  ← travail individuel (Noah / Lorenzo) avant synthèse
```

## Données

Le dossier `data/` **n'est pas versionné** (volumineux). Il est fourni avec le kit du module et doit être placé à la
racine du dépôt :

```text
data/processed/projet_C/online_retail.csv   ← transactions brutes (541 909 lignes)
data/processed/projet_C/daily_sales.csv     ← CA par jour calendaire (374 jours, 0 = jour fermé) : utilisé par le J4
data/processed/projet_C/weekly_sales.csv
data/dictionnaires/  data/samples/
```

Source : **UCI Online Retail** — https://archive.ics.uci.edu/dataset/352/online+retail (licence CC BY 4.0).
`outputs/J1/transactions_clean.csv` (≈ 50 Mo) n'est pas versionné non plus : il est recréé par le cahier J1 (étape 1.4.e).

## Installation

```bash
python -m venv .venv
# Windows PowerShell : .\.venv\Scripts\Activate.ps1     cmd : .venv\Scripts\activate.bat     Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
```

Cahiers J1 à J3 : `jupyter lab` depuis la racine du dépôt (environnement activé), puis `Kernel > Restart & Run All`.

## Lancer le service (Jour 4) — dans l'ordre

Toutes les commandes se lancent **depuis le dossier `app/`**, environnement activé.

```bash
cd app
python train_model.py                                    # 1. entraîne -> models/model.joblib + models/model.json
python -c "import joblib; m = joblib.load('models/model.joblib'); print(type(m))"   # 2. rechargement : <class 'sklearn.pipeline.Pipeline'>
uvicorn api.main:app --reload                            # 3. API : http://127.0.0.1:8000/docs
streamlit run webapp/app.py                              # 4. WebApp, dans un 2e terminal : http://localhost:8501
pytest -q                                                # 5. tests : 15 passed
```

`train_model.py` affiche les métriques de test, identiques au cahier J3 (étape 3.3.b) :
MAE 13 478 £, RMSE 18 407 £, R² 0,003, biais −10 584 £, naïf J-7 13 892 £.

### Exemple de requête

Le corps contient la date à prévoir et le CA des 28 jours précédents, de J-28 à J-1 (0 pour un jour fermé) :

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemple.json
```

Réponse réelle :

```json
{"target_date":"2011-12-12","predicted_revenue":46947.26,"model_mae_on_test":13478.4305,"model_version":"1.0.0","warnings":[]}
```

| Endpoint | Rôle |
|---|---|
| `GET /health` | état du service et du modèle |
| `POST /predict` | prévision du CA d'un jour (200), contrat non respecté (422), samedi refusé (400), modèle absent (503) |
| `GET /model-info` | fiche du modèle `models/model.json` (bonus C4.1) |

Avertissements renvoyés dans `warnings` : date à plus de 90 jours de la fin de l'entraînement (risque de dérive),
dimanche, historique avec beaucoup de jours à 0, prévision ramenée à 0.

### Avec Docker (bonus)

```bash
cd app
python train_model.py            # le modèle est copié dans l'image
docker compose up --build        # WebApp : http://localhost:8501   API : http://localhost:8000/docs
docker compose down --rmi local  # arrêt et nettoyage
```

## Performances

| Évaluation | Modèle | MAE | RMSE | R² | Biais |
|---|---|---|---|---|---|
| Test (30/09 → 08/12/2011, 60 jours, ouvert une fois) | Ridge optimisée (α = 34,7) | 13 478 £ | 18 407 £ | 0,003 | −10 584 £ |
| Test | naïf J-7 | 13 892 £ | 18 104 £ | 0,035 | −2 424 £ |
| Validation (21/07 → 29/09/2011) | Ridge optimisée | 10 724 £ | 15 566 £ | 0,15 | −4 826 £ |
| Validation | MLP 32-16 (Keras) | 10 965 £ | 15 161 £ | 0,19 | −2 226 £ |

IC bootstrap à 95 % de la MAE de test : [10 361 ; 16 799] £. Le modèle mis en production est ré-entraîné sur tout
l'historique (284 jours ouverts et complets) ; les métriques ci-dessus restent celles du test.

## Livrables

| Jour | Livrables |
|---|---|
| J1 | `notebooks/tp/TP_J1_C.ipynb`, `outputs/J1/tableau_qualite.csv` (+ `transactions_clean.csv` régénérable) |
| J2 | `notebooks/tp/TP_J2_C.ipynb`, `outputs/J2/tableau_comparatif.csv`, `outputs/J2/segments.csv` (RFM + K-Means, k = 4) |
| J3 | `notebooks/tp/TP_J3_C.ipynb`, `models/modele_optimise.joblib`, `outputs/J3/comparaison_ml_dl.csv` |
| J4 | `app/` complété, `app/models/model.json` (+ `model.joblib`), `preuves_J4/`, ce README, `note_methodologique.pdf` |

## Auteurs

Noah BELLO et Lorenzo — répartition détaillée dans `CONTRIBUTIONS.md`.
