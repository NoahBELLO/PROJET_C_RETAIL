# Ma contribution — Jour 4 (Lorenzo)

Au J4, le livrable est du code (`app/`) et non un cahier : j'ai donc travaillé directement dans `app/`.
Ce dossier contient la source de la note méthodologique et ce récapitulatif.

## Fichiers

- `app/train_model.py`, `app/api/schemas.py`, `app/api/main.py`, `app/webapp/app.py`, `app/tests/test_api.py`, `app/tests/test_webapp.py` : les TODO 4.1 à 4.5 complétés.
- `app/models/model.json` (fiche du modèle) et `app/models/model.joblib` (régénérable avec `python train_model.py`).
- `app/exemple.json` : la requête d'exemple utilisée avec curl.
- `preuves_J4/` : `recette_api.md` (les 7 cas de la recette avec les vraies réponses de l'API), `01_docs_schema.png` (page /docs), `pytest.txt`, `train_model.txt`.
- `note_methodologique.pdf` (à la racine), généré à partir de `contributions/Lorenzo/J4/note_methodologique.html` et de la figure `fig_test_residus.png`.
- `README.md` (racine) réécrit pour l'étape 4.6.a.

## Ce que j'ai fait

| Activité | Étapes | Mes résultats | Pareil que le PDF ? |
|---|---|---|---|
| 4.1 Entraînement | 4.1.a → f | 284 jours (224 dev + 60 test) ; MAE 13 478 £, RMSE 18 407 £, R² 0,003, biais −10 584 £, naïf 13 892 £ ; rechargement → `<class 'sklearn.pipeline.Pipeline'>` | oui (identiques au J3) |
| 4.2 Contrat et /predict | 4.2.a → c | 28 valeurs ≥ 0, `extra="forbid"`, exemple ; prévision ≥ 0 ; avertissement de dérive au-delà de 90 jours ; samedi → 400 | oui |
| 4.3 Erreurs et recette | 4.3.a → b | 503 / 500 générique ; exemple → 200 (46 947 £) ; 27 valeurs → 422 ; champ manquant → 422 `missing` ; champ en trop → 422 `extra_forbidden` ; samedi → 400 | oui |
| 4.4 Streamlit | 4.4.a → d | date + tableau des 28 jours ; `st.metric` (CA prévu, erreur moyenne) ; avertissements ; API arrêtée → message « API injoignable » ; limites dans un `st.info` | oui |
| 4.5 Tests | 4.5.a → f | `pytest -q` → **10 passed** | oui |
| 4.6 Documentation | 4.6.a → c | README racine ; note de 6 pages (sections 1 à 7 + questions de recul) | — |

Bonus : C4.1 (`GET /model-info`). Je n'ai pas fait C4.2, C4.3, ni A4.x.

## À voir ensemble

- **Captures** : `01_docs_schema.png` (page /docs, faite automatiquement) et `02_webapp_prediction.png` (WebApp avec une prévision, faite à la main). Les 7 cas de la recette 4.3.b sont dans `preuves_J4/recette_api.md` (vraies réponses, obtenues avec curl). Si le formateur veut une capture « Try it out » par cas, il faut les faire à la main dans /docs.
- Avertissement en plus du PDF : si plus de 8 jours de l'historique sont à 0 £, l'API prévient (saisie probablement fausse).
- La note reprend les réponses des cahiers (1.1, 1.3.f, 2.5.b, 3.6.b) : à relire ensemble, surtout la partie MLOps (section 7).
- Le Docker (bonus) n'a pas été testé : Docker Desktop est installé mais n'était pas démarré. Pour l'essayer : lancer Docker Desktop, puis `docker compose up --build` depuis `app/`.
