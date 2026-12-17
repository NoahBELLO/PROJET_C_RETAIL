# Ma contribution — Jour 3 (Lorenzo)

Ce dossier contient mon travail perso pour le Jour 3. Le même contenu a été reporté dans le cahier officiel
`notebooks/tp/TP_J3_C.ipynb`, avec les sorties dans `outputs/J3/` et le modèle dans `models/`.

## Fichiers

- `TP_J3_C_contribution_Lorenzo.ipynb` : le cahier J3 complété (étapes 3.1.a à 3.6.b + questions de recul), exécuté sans erreur.
- `models/modele_optimise.joblib` : la Ridge optimisée, entraînée sur train + validation (étape 3.3.g), reprise au Jour 4.
- `outputs/comparaison_ml_dl.csv` : le tableau comparatif ML / DL (étape 3.6.a).

## Ce que j'ai fait

| Activité | Étapes | Mes résultats | Pareil que le PDF ? |
|---|---|---|---|
| 3.1 Validation croisée | 3.1.a → c | dev = 224 jours ; MAE CV : Ridge 8 623 ± 2 400 £ ; linéaire 8 732 £ ; Gradient Boosting 9 728 £ ; naïf 11 264 ± 3 413 £ ; écarts entre modèles < 1 écart-type | oui |
| 3.2 Optimisation | 3.2.a → c | α = 34,7 ; MAE CV 8 563 £ ; biais par pli −1 296 / −6 043 / +721 / −1 818 / −7 051 £ ; plus grosse erreur le 20/09/2011 ; pas de correction | oui |
| 3.3 Test (une seule fois) | 3.3.a → g | MAE 13 478 £, RMSE 18 407 £, R² 0,003, biais −10 584 £ (naïf 13 892 £) ; lundi 23 032 £ / dimanche 8 104 £ ; IC 95 % [10 361 ; 16 799] £ ; modèle sauvegardé | oui |
| 3.4 MLP | 3.4.a → e | 929 paramètres ; arrêt à 100 epochs, meilleure 80 ; MAE validation 10 965 £, R² 0,19, biais −2 226 £ | oui |
| 3.5 Diagnostic | 3.5.a → c | réseau 256-256-128 : val_loss minimale à l'epoch 15, MAE finale 12 733 £ (PDF : 12 844 £) ; lr 10⁻⁴ / 10⁻³ / 10⁻¹ : 3,31 / 2,25 / 1,93 puis 3,15 | oui (petit écart Keras en 3.5.a) |
| 3.6 ML / DL | 3.6.a → b | Ridge optimisée 10 724 £ ; MLP 10 965 £ ; Gradient Boosting 11 207 £ ; naïf 12 592 £ ; analyse rédigée | oui |
| Questions de recul | 1 → 5 | réponses écrites | — |

Je n'ai pas fait les parties bonus (C3.x et A3.x).

## À voir ensemble

- En 3.2.c je ne corrige pas le biais : il change trop d'un pli à l'autre (+721 à −7 051 £).
- Sur le test, la Ridge ne bat pas clairement le naïf (13 478 contre 13 892 £, et le naïf est dans l'intervalle bootstrap) : à dire honnêtement dans la note du J4.
- Le gros biais négatif du test vient de la période de Noël, que le modèle n'a jamais vue à l'entraînement (les données commencent le 04/01/2011).
- Le texte de 3.6.b est à reprendre dans la note méthodologique du Jour 4.
- Les temps d'entraînement (`temps_s`) changent un peu à chaque exécution, c'est normal.
