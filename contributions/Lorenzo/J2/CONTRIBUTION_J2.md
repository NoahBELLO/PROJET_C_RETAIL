# Ma contribution — Jour 2 (Lorenzo)

Ce dossier contient mon travail perso pour le Jour 2. Le même contenu a été reporté dans le cahier officiel
`notebooks/tp/TP_J2_C.ipynb`, avec les sorties dans `outputs/J2/`.

## Fichiers

- `TP_J2_C_contribution_Lorenzo.ipynb` : le cahier J2 complété (étapes 2.1.a à 2.5.b + questions de recul), exécuté sans erreur.
- `outputs/tableau_comparatif.csv` : le tableau comparatif des modèles (étape 2.3.a).
- `outputs/segments.csv` : les segments RFM des 4 334 clients (étape 2.4.f).

## Ce que j'ai fait

| Activité | Étapes | Mes résultats | Pareil que le PDF ? |
|---|---|---|---|
| 2.1 Protocole | 2.1.a → d | train 164 / val 60 / test 60 jours ; naïf J-7 MAE 12 592 £ ; moyenne mobile 28 j 11 949 £ ; métrique principale = MAE | oui |
| 2.2 Algorithmes | 2.2.a → c | MAE validation : KNN 10 858 £ ; Ridge 10 901 £ ; linéaire 11 142 £ ; Gradient Boosting 11 207 £ (MAE train 2 200 £) ; Random Forest 11 297 £ ; biais tous négatifs | oui |
| 2.3 Complexité | 2.3.a → c | MAE train de 6 762 £ (profondeur 1) à 37 £ (profondeur 12) ; MAE validation entre 11 430 et 12 970 £ | oui |
| 2.4 Segmentation | 2.4.a → f | date de référence 10/12/2011 ; 4 334 clients ; silhouette 0,434 (k=2), 0,342 (k=3), 0,337 (k=4) ; k = 4 retenu ; Champions 686 clients = 64 % du CA ; Fidèles 1 182 (24 %) ; Nouveaux 820 ; Perdus 1 646 (6,5 %) | oui |
| 2.5 Justification | 2.5.a → b | biais de −4 651 à −5 283 £ ; modèle retenu : Ridge (α = 10) | oui |
| Questions de recul | 1 → 5 | réponses écrites | — |

Je n'ai pas fait les parties bonus (C2.x et A2.x).

## À voir ensemble

- En 2.4.b j'ai pris k = 4 comme la correction (k = 2 a la meilleure silhouette mais n'est pas utilisable pour le marketing).
- En 2.5.b je retiens la Ridge plutôt que le KNN (43 £ d'écart seulement, mais la Ridge est interprétable et peut suivre une hausse du CA).
- En 2.4.e (Ward) : les deux méthodes séparent bien les clients actifs et les clients perdus, mais les frontières du milieu bougent.
- Le temps d'entraînement (`temps_s`) change un peu à chaque exécution, c'est normal.
