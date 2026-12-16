# Ma contribution — Jour 3 (Noah)

Ce dossier contient mon travail perso pour le Jour 3. Ce n'est **pas** le fichier à rendre :
le cahier officiel `notebooks/tp/TP_J3_C.ipynb` n'a pas été modifié, on le remplira ensemble pendant la synthèse.

## Fichiers

- `TP_J3_C_contribution_Noah.ipynb` : le cahier J3 complété (étapes 3.1.a à 3.6.b + questions de recul), exécuté sans erreur (≈ 2 min, dont ≈ 1 min 30 pour les réseaux).
- `outputs/comparaison_ml_dl.csv` : le tableau comparatif ML / DL (étape 3.6.a).
- `models/modele_optimise.joblib` : la Ridge optimisée entraînée sur le jeu de développement (étape 3.3.g).

## Ce que j'ai fait

| Activité | Étapes | Mes résultats | Pareil que le PDF ? |
|---|---|---|---|
| 3.1 Validation croisée | 3.1.a → c | dev = 224 jours (04/01 → 29/09/2011) ; Ridge 8 623 ± 2 400 £ ; linéaire 8 732 £ ; Gradient Boosting 9 728 £ ; naïf 11 264 ± 3 413 £ ; pli 5 (septembre) le plus dur ; écarts < 1 écart-type | oui |
| 3.2 Optimisation | 3.2.a → c | α = 34,7 ; MAE CV 8 563 £ ; biais par pli −1 296 / −6 043 / +721 / −1 818 / −7 051 £ ; pire erreur le 20/09/2011 (103 351 £ réel, 37 022 £ prévu) ; pas de correction de niveau | oui |
| 3.3 Test (une seule fois) | 3.3.a → g | Ridge MAE 13 478 £, RMSE 18 407 £, R² 0,003, biais −10 584 £ ; naïf MAE 13 892 £, RMSE 18 104 £, R² 0,035 ; lundi 23 032 £ / mercredi 17 014 £ / dimanche 8 104 £ ; IC 95 % [10 361 ; 16 799] £ ; modèle sauvegardé et rechargé (assert OK) | oui |
| 3.4 MLP | 3.4.a → e | (164, 11) ; 929 paramètres (main = `count_params()`) ; arrêt epoch 100, meilleure 80 ; validation MAE 10 965 £, RMSE 15 161 £, R² 0,19, biais −2 226 £ | oui |
| 3.5 Diagnostic | 3.5.a → c | réseau 256-256-128 : val_loss min à l'epoch 15, MAE finale 12 927 £ (PDF : 12 844 £) ; lr 10⁻⁴ : 3,31 / 3,31 ; 10⁻³ : 2,25 / 2,29 ; 10⁻¹ : 1,93 puis 3,02 (PDF : 3,13) | oui, à l'arrondi près (calcul TensorFlow pas 100 % déterministe) |
| 3.6 Comparaison | 3.6.a → b | Ridge optimisée 10 724 £ ; MLP 10 965 £ ; Gradient Boosting 11 207 £ ; naïf 12 592 £ ; recommandation : Ridge | oui |
| Questions de recul | 1 → 5 | réponses écrites | — |

Je n'ai pas fait les parties bonus (C3.x et A3.x).

## À voir ensemble pendant la synthèse

- **Lorenzo** : relire / compléter les réponses rédigées (3.1.c, 3.2.c, 3.3.d, 3.3.f, 3.5.c, 3.6.b, questions de recul) ; la 3.6.b sera reprise dans la note méthodologique du J4.
- En 3.1.b, l'écart-type est calculé avec `ddof=0` (comme `cv_results_` de scikit-learn) pour retrouver le ± 2 400 £ du PDF.
- En 3.3.f, `learning_curve` avec `TimeSeriesSplit` est limité au plus petit train (74 jours) : c'est normal, je l'ai expliqué dans la réponse.
- Le test est en pleine montée vers Noël (CA moyen 49 602 £ contre 25 119 £ sur le train) : c'est ce qui explique le gros biais négatif et le R² proche de 0. Le modèle fait à peine mieux que le naïf sur le test : à assumer dans l'analyse.
- Quand on recopie dans le cahier officiel : **ne pas recopier la cellule des imports**, il faut garder `OUT = ROOT / "outputs" / "J3"` et `MODELS = ROOT / "models"` (le J4 reprend `models/modele_optimise.joblib`).
- La 2e cellule « Votre réponse » du cahier officiel (questions de recul) est mal titrée « étape 3.6.b » ; je l'ai renommée « questions de recul » dans ma copie.
- À la fin : Restart & Run All, vérifier `models/modele_optimise.joblib` et `outputs/J3/comparaison_ml_dl.csv`, compléter `CONTRIBUTIONS.md`.
