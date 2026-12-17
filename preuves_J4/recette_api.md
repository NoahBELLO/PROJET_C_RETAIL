# Recette de l'API — étape 4.3.b

API lancée depuis `app/` avec `uvicorn api.main:app` (modèle 1.0.0 entraîné par `python train_model.py`).
Chaque cas a été envoyé à la vraie API (serveur démarré) ; les réponses ci-dessous sont les réponses réelles.
Le même corps de requête peut être rejoué dans http://127.0.0.1:8000/docs (« Try it out »).

| # | Cas | Requête | Code attendu | Code obtenu |
|---|---|---|---|---|
| 1 | requête valide (l'exemple du schéma) | `exemple.json` (lundi 12/12/2011) | 200 | **200** |
| 2 | hors bornes : 27 valeurs | liste de 27 montants | 422 | **422** `too_short` |
| 3 | hors bornes : montant négatif | 27 × 42 000 + −500 | 422 | **422** `value_error` |
| 4 | champ manquant | corps sans `last_28_days_revenue` | 422 | **422** `missing` |
| 5 | champ en trop | exemple + `"revenue": 50000` | 422 | **422** `extra_forbidden` |
| 6 | samedi (règle métier) | exemple avec `2011-12-10` | 400 | **400** |
| 7 | date lointaine (avertissement) | exemple avec `2012-06-04` | 200 + warning | **200** + « risque de dérive » |

Capture : `01_docs_schema.png` — page `/docs`, endpoint `POST /predict` : on voit l'exemple pré-rempli et la réponse attendue. Dans l'onglet « Schema », les bornes `minItems: 28` / `maxItems: 28` et `additionalProperties: false` apparaissent (vérifié aussi dans `/openapi.json`).

## 1. Requête valide → 200

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemple.json
```

```json
{"target_date":"2011-12-12","predicted_revenue":46947.26,"model_mae_on_test":13478.4305,"model_version":"1.0.0","warnings":[]}
```

Commentaire : prévision positive (46 947 £ pour un lundi), avec l'erreur moyenne du modèle sur le test (13 478 £) et sa version.

## 2. Liste de 27 valeurs → 422

```json
{"detail":[{"type":"too_short","loc":["body","last_28_days_revenue"],"msg":"List should have at least 28 items after validation, not 27", "...": "..."}]}
```

Commentaire : Pydantic refuse la requête avant la prédiction ; le message dit quel champ est en cause et pourquoi.

## 3. Montant négatif → 422

```json
{"detail":[{"type":"value_error","loc":["body","last_28_days_revenue"],"msg":"Value error, un chiffre d'affaires ne peut pas être négatif (positions [27])", "...": "..."}]}
```

Commentaire : c'est notre validateur `montants_positifs` ; il indique la position de la valeur fautive (J-1).

## 4. Champ manquant → 422

```json
{"detail":[{"type":"missing","loc":["body","last_28_days_revenue"],"msg":"Field required","input":{"target_date":"2011-12-12"}}]}
```

## 5. Champ en trop → 422

```json
{"detail":[{"type":"extra_forbidden","loc":["body","revenue"],"msg":"Extra inputs are not permitted","input":50000}]}
```

Commentaire : `extra="forbid"` : un champ inconnu (ici `revenue`, qui serait une fuite de la cible) est refusé au lieu d'être ignoré en silence.

## 6. Samedi → 400

```json
{"detail":"Le samedi n'est pas prévu : aucune vente n'a été observée ce jour-là dans les données."}
```

Commentaire : la requête respecte le contrat (pas 422) mais elle est refusée par une règle métier (400).

## 7. Date à plus de 90 jours de la fin de l'entraînement → 200 + avertissement

```json
{"target_date":"2012-06-04","predicted_revenue":46947.26,"model_mae_on_test":13478.4305,"model_version":"1.0.0","warnings":["Date à 179 jours de la fin des données d'entraînement (2011-12-08) : risque de dérive, la prévision est peu fiable."]}
```

## Autres vérifications

- `GET /health` → `{"status":"ok","model_loaded":true,"model_version":"1.0.0"}`.
- `GET /model-info` (bonus C4.1) → 200, renvoie la fiche `models/model.json`.
- Capture `02_webapp_prediction.png` — WebApp dans le navigateur, API démarrée : barre latérale « API joignable — modèle chargé (version 1.0.0) », jour à prévoir lundi 12/12/2011, tableau modifiable des 28 jours précédents (samedis à 0), puis après « Prédire » : **CA prévu 44 529 £** et **erreur moyenne du modèle ± 13 478 £**, version 1.0.0.
- WebApp (`streamlit run webapp/app.py`) avec l'API démarrée, vérifiée aussi avec `streamlit.testing.v1.AppTest` : barre latérale « API joignable — modèle chargé (version 1.0.0) » ; encadré des limites affiché ; clic sur « Prédire » → `CA prévu le 12/12/2011 : 44 529 £` et `Erreur moyenne du modèle (test) : ± 13 478 £` (le tableau est pré-rempli avec des valeurs typiques, d'où une prévision différente du cas 1) ; samedi → avertissement dans l'interface puis « Erreur 400 : Le samedi n'est pas prévu… ».
- WebApp avec l'API arrêtée : message « API injoignable à l'adresse … Démarrez-la … `uvicorn api.main:app --reload` », sans plantage (test automatique `test_webapp_api_arretee`, voir `pytest.txt`).
- Sortie complète de l'entraînement et du rechargement dans un autre processus : `train_model.txt`.
