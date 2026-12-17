# Application du projet — Jour 4

Service de prévision du chiffre d'affaires journalier : script d'entraînement, API FastAPI, WebApp Streamlit, tests.
Chaque partie du code porte le numéro de l'étape 4.x.y du document de TP. Instructions complètes, exemple de requête
et performances : `README.md` à la racine du dépôt.

```text
app/
├── train_model.py       4.1   entraîne et sérialise le Pipeline complet -> models/model.joblib + model.json
├── api/
│   ├── features.py            variables calculées, partagées par l'entraînement et l'API
│   ├── schemas.py       4.2.a contrat d'entrée Pydantic (28 montants >= 0, champs inconnus refusés)
│   └── main.py          4.2.b-c, 4.3.a  /health, POST /predict, /model-info, gestion des erreurs (400, 422, 503, 500)
├── webapp/app.py        4.4   interface Streamlit qui APPELLE l'API
├── tests/               4.5   tests pytest (test_api.py) et test de l'interface (test_webapp.py)
├── models/                    model.joblib + model.json, produits par train_model.py
├── exemple.json               requête d'exemple pour curl
└── Dockerfile, docker-compose.yml   déploiement (bonus)
```

## Commandes (depuis ce dossier `app/`, environnement Python activé)

```bash
python train_model.py                                    # 1. entraîner -> models/
python -c "import joblib; print(type(joblib.load('models/model.joblib')))"   # 2. rechargement dans un autre processus
uvicorn api.main:app --reload                            # 3. API : http://127.0.0.1:8000/docs
streamlit run webapp/app.py                              # 4. WebApp (2e terminal) : http://localhost:8501
pytest -q                                                # 5. tests (15 passed)
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemple.json
```

Variable d'environnement de la WebApp : `API_URL` (défaut `http://127.0.0.1:8000`).
