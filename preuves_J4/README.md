# Preuves du Jour 4

Captures réalisées sur l'API lancée en local (`uvicorn api.main:app`, depuis `app/`) et la WebApp
(`streamlit run webapp/app.py`), avec le modèle produit par `python train_model.py`. Chaque capture porte en haut
un bandeau qui rappelle le cas testé et le résultat attendu.

## Recette manuelle de l'API dans `/docs` (étape 4.3.b)

| Capture | Cas | Résultat obtenu | Commentaire |
|---|---|---|---|
| `00_schema_predictioninput.png` | Schéma `PredictionInput` (4.2.a) | bornes `28 items`, `Additional properties: forbidden`, exemple | Le contrat est visible dans la documentation : un utilisateur sait ce qu'il doit envoyer. |
| `01_requete_valide.png` | Exemple du schéma (lundi 12/12/2011) | **200**, prévision 46 947 £, MAE 13 478 £, version 1.0.0 | Prévision positive et cohérente avec un lundi de décembre ; la MAE du modèle est renvoyée pour donner l'ordre de grandeur de l'erreur. |
| `02_hors_bornes_27_valeurs.png` | Liste de 27 montants | **422**, `too_short` | Pydantic refuse la requête avant d'appeler le modèle : pas de prévision absurde. |
| `03_champ_manquant.png` | Corps sans `last_28_days_revenue` | **422**, `missing` | Le champ obligatoire manquant est nommé dans `loc`. |
| `04_champ_en_trop.png` | Champ `revenue` ajouté | **422**, `extra_forbidden` | `extra="forbid"` : un champ inconnu (faute de frappe, fuite de la cible) est refusé au lieu d'être ignoré. |
| `05_samedi_400.png` | Samedi 10/12/2011 | **400** | La requête respecte le contrat (pas 422) mais est refusée par la règle métier : aucune vente n'est jamais observée le samedi. |
| `06_avertissement_derive.png` | 04/06/2012 (complément) | **200** + avertissement « risque de dérive » | 179 jours après la fin de l'entraînement : la prévision est donnée mais signalée comme moins fiable. |

`recette_api.txt` rejoue ces cas avec `curl` (réponses réelles complètes), plus le montant négatif (422
`value_error`), un historique entièrement à 0 (200, prévision ≥ 0) et `GET /model-info`.

## WebApp Streamlit (activité 4.4)

| Capture | Cas | Commentaire |
|---|---|---|
| `07_webapp_prediction.png` | API démarrée, clic sur « Prédire » | Saisie de la date et des 28 jours précédents (pré-remplis, 0 le samedi) ; résultat en `st.metric` : CA prévu (35 705 £) et erreur moyenne du modèle (± 13 478 £), version du modèle ; limites du modèle affichées en permanence (`st.info`) ; état de l'API dans la barre latérale. |
| `08_webapp_api_arretee.png` | API arrêtée, clic sur « Prédire » | Message clair « API injoignable » avec l'adresse et la commande de lancement ; aucune trace Python, l'interface ne plante pas (vérification T4.6). |

## Tests automatisés (activité 4.5)

`pytest.txt` : sortie de `pytest -v` puis `pytest -q` lancés depuis `app/` — **15 passed** (4.5.a à 4.5.f, plus les
tests du 503 sans modèle, du 500 générique sans trace, de l'avertissement de dérive et de `/model-info`).
