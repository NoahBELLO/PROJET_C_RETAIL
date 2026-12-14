# Ma contribution — Jour 1 (Noah)

Ce dossier contient mon travail perso pour le Jour 1. Ce n'est **pas** le fichier à rendre :
le cahier officiel `notebooks/tp/TP_J1_C.ipynb` n'a pas été modifié, on le remplira ensemble.

## Fichiers

- `TP_J1_C_contribution_Noah.ipynb` : le cahier J1 complété (étapes 1.1.a à 1.5.e + questions de recul), exécuté sans erreur.
- `outputs/tableau_qualite.csv` : le tableau qualité (étape 1.2.f).
- `outputs/transactions_clean.csv` : les transactions nettoyées (étape 1.4.e). Le fichier fait 50 Mo donc il n'est pas mis sur Git, le cahier le recrée.

## Ce que j'ai fait

| Activité | Étapes | Mes résultats | Pareil que le PDF ? |
|---|---|---|---|
| 1.1 Problématique | 1.1.a → e | réponses écrites | — |
| 1.2 Qualification | 1.2.a → f | 541 909 lignes ; 135 080 CustomerID manquants ; 5 268 doublons ; 9 288 annulations ; 4 372 clients | oui |
| 1.3 Exploration | 1.3.a → f | R-U = 84,6 % du CA ; 53 samedis sans vente ; seuil IQR 38,63 £ | oui |
| 1.4 Préparation | 1.4.a → e | 522 540 lignes après nettoyage ; 4 334 clients ; écart de 404 119 £ avec daily_sales ; test du 30/09 au 08/12/2011 | oui |
| 1.5 Régressions | 1.5.a → e | β1 = 533 £/facture, R² = 0,59 ; MAE naïf 13 892 £ ; régression 13 704 £ ; au hasard 7 454 £ ; enrichie 12 291 £ | oui |
| Questions de recul | 1 → 5 | réponses écrites | — |

Je n'ai pas fait les parties bonus (C1.x et A1.x).

## À voir ensemble pendant la synthèse

- En 1.1.d j'ai dit que la sous-prévision coûte plus cher que la sur-prévision : c'est mon avis, à discuter.
- En 1.5.e j'ai gardé les mêmes jours de test qu'en 1.5.b (le train passe à 224 jours).
- Quand on recopie dans le cahier officiel : **ne pas recopier la cellule des imports**, il faut garder `OUT = ROOT / "outputs" / "J1"`.
- À la fin : Restart & Run All, vérifier que les 2 fichiers sont bien dans `outputs/J1/`, compléter `CONTRIBUTIONS.md`.
