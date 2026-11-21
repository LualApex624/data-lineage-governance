# Étape B — Critical Fields (champs critiques)

## C'est quoi ?
Tous les champs n'ont pas le même poids. Un champ est **critique** si une erreur dessus
fausse directement le reporting financier.

**Utilité** : on concentre les contrôles sur ce qui compte vraiment. Contrôler 100 % des champs
coûte cher et noie les équipes sous les alertes.

## Classification

| Champ | Importance | Risque si erroné | Contrôles associés |
|-------|-----------|------------------|--------------------|
| `trade_id` | **Critique** | Doublons, transaction non identifiable | présent + unique (CP1) |
| `trade_date` | **Critique** | Erreur de reporting (mauvais jour) | présente (CP1), ligne bien chargée au DWH (CP3) |
| `amount` | **Critique** | Mauvaise valorisation | présent (CP1), inchangé après ETL (CP2) |
| `currency` | **Critique** | Erreur de conversion | présente + code valide (CP1), inchangée après ETL (CP2) |
| `counterparty`, `trading_desk` | Moyenne | Mauvaise attribution | hors périmètre du projet |
| `description` | Faible | Information manquante | aucun |

Version lisible par une machine : [`data/critical_fields.csv`](../data/critical_fields.csv).

## Dans le jeu de données
- 15 transactions n'ont pas de `description` : **aucun contrôle, aucun impact** (champ non critique).
- Des transactions sans `amount`, `currency`, `trade_date` ou `trade_id` : **détectées** (champs critiques).

La légende de CP1, CP2 et CP3 est dans [`04_control_points.md`](04_control_points.md).
