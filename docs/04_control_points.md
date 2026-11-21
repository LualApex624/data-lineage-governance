# Étape D — Control Points (points de contrôle)

## C'est quoi ?
Des vérifications placées **à des endroits précis de la chaîne**, pour détecter un problème
**le plus tôt possible**, avant qu'il n'arrive dans le reporting.

**Utilité** : plus une erreur est détectée tôt, moins elle coûte cher à corriger, et on sait
immédiatement quelle équipe doit agir.

```mermaid
flowchart LR
    S["Source"] -->|"CP1 — réception"| E["Integration (ETL)"]
    E -->|"CP2 — après transformation"| D["Data Warehouse"]
    D -->|"CP3 — avant reporting"| R["Reporting"]
```

## Les 7 contrôles
Définis en SQL dans [`sql/controls.sql`](../sql/controls.sql), exécutés par `python/run_controls.py`.

| Point | Contrôle | Ce qu'on vérifie | Responsable si anomalie |
|-------|----------|------------------|-------------------------|
| **CP1** Réception | `mandatory_fields` | `trade_id`, `trade_date`, `amount`, `currency` sont renseignés | Trading Operations |
| CP1 | `duplicate_trade_id` | un `trade_id` n'apparaît qu'une fois | Trading Operations |
| CP1 | `valid_currency` | la devise est dans la liste EUR / USD / GBP / CHF | Trading Operations |
| **CP2** Après ETL | `amount_unchanged` | le montant source = le montant après transformation | IT / Data Engineering |
| CP2 | `currency_unchanged` | la devise source = la devise après transformation | IT / Data Engineering |
| **CP3** Avant reporting | `no_lost_rows` | toute ligne du staging est bien dans le DWH | IT / Data Engineering |
| CP3 | `report_matches_dwh` | les totaux du rapport = les totaux recalculés depuis le DWH | Reporting Team |

## Ce que les contrôles trouvent dans le jeu de données

| Origine de l'anomalie | Anomalie injectée | Détectée par |
|-----------------------|-------------------|--------------|
| Source (saisie) | champs critiques manquants, doublons, codes devise invalides | CP1 |
| ETL (bug n°1) | montants × 100 (erreur d'unité) pour Bank D / USD | CP2 `amount_unchanged` |
| ETL (bug n°2) | CHF transformé en EUR pour Bank F | CP2 `currency_unchanged` |
| Chargement DWH | lignes sans `trade_date` rejetées en silence | CP3 `no_lost_rows` (et CP1 en amont) |
| Reporting | aucune erreur propre au reporting | CP3 `report_matches_dwh` = 0 anomalie |

Sans CP2, les bugs ETL passeraient inaperçus et le reporting afficherait des montants faux
(le total USD du rapport vaut environ 14 fois celui de la source : 2,4 Md contre 167 M).

## Remarques
- Une même ligne peut être signalée à **deux points** (ex. une ligne sans date : CP1, puis CP3).
  C'est voulu : CP1 la détecte au plus tôt ; CP3 est le filet de sécurité.
- Les contrôles vérifient la **conformité au lineage documenté** ([étape A](01_data_lineage.md)) :
  la documentation dit « amount conservé tel quel », CP2 vérifie que c'est vrai.
- Chaque anomalie est inscrite dans la table `dq_issues` avec son responsable, sa date de
  détection et son statut (`Open` / `Closed`). Cette table alimente les KPI
  ([étape E](05_kpi_design.md)).
- Le suivi (dates de détection, résolution) est **simulé** avec une seed fixe : la vraie donnée
  viendrait d'un outil de ticketing.
