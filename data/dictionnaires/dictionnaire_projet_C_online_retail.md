# Projet C — Online Retail (UCI #352)

Fichier : `data/processed/projet_C/online_retail.csv` — 541 909 lignes × 8 colonnes, 1 ligne = 1 produit d'une facture. Aucune donnée de stock.

| Colonne | Type | Rôle | Description | Remarques |
|---|---|---|---|---|
| `InvoiceNo` | texte | identifiant | Numéro de facture (6 chiffres) | préfixe 'C' = annulation (9 288 lignes) ; 'A' = ajustement (3 lignes) |
| `StockCode` | texte | identifiant | Code produit (5 chiffres + éventuelle lettre) | codes non-produits : POST, DOT, M, D, S, C2, AMAZONFEE, BANK CHARGES, CRUK, B, gift_* |
| `Description` | texte | explicative | Libellé du produit |  |
| `Quantity` | entier | explicative | Quantité de la ligne | 10 624 lignes <= 0 (retours, annulations) |
| `InvoiceDate` | date-heure | temps | Date et heure de la facture | dernier jour partiel |
| `UnitPrice` | réel (£) | explicative | Prix unitaire en livres sterling | 2 517 lignes <= 0 |
| `CustomerID` | entier (lu comme réel) | identifiant | Identifiant client | indispensable au RFM |
| `Country` | catégorielle | explicative | Pays du client |  |
