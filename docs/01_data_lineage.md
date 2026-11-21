# Étape A — Comprendre le Data Lineage

## C'est quoi ?
Le **Data Lineage** (traçabilité des données) documente le parcours d'une donnée,
de sa création jusqu'à son utilisation finale.

**Utilité** : si un montant est faux dans le reporting, on remonte la chaîne couche par
couche pour trouver **où** l'erreur est apparue, donc **qui** doit la corriger.

## La chaîne du projet

```mermaid
flowchart LR
    A["1. Source<br/>Trading System<br/><code>src_trades</code>"] -->|ETL : extraction + transformation| B["2. Integration<br/>Staging<br/><code>stg_trades</code>"]
    B -->|chargement| C["3. Data Warehouse<br/><code>dwh_trades</code>"]
    C -->|agrégation| D["4. Reporting<br/><code>rpt_daily_positions</code>"]
```

| # | Couche | Table | Rôle |
|---|--------|-------|------|
| 1 | Source (Trading System) | `src_trades` | Les transactions financières brutes, telles que saisies |
| 2 | Integration (ETL) | `stg_trades` | Extraction et transformation des données |
| 3 | Data Warehouse | `dwh_trades` | Centralisation et stockage |
| 4 | Reporting | `rpt_daily_positions` | Positions quotidiennes par date et par devise |

## Lineage au niveau des champs
Le fichier [`data/lineage_map.csv`](../data/lineage_map.csv) décrit, champ par champ,
la transformation appliquée à chaque étape.

## La clé technique `row_id`
Chaque ligne reçoit un `row_id` à l'entrée (numéro de ligne du fichier source) et le
conserve dans toutes les couches. C'est ce qui permet de **retrouver la même transaction**
à chaque étape, même quand `trade_id` est manquant ou dupliqué.
Le script `python/trace_lineage.py` s'appuie dessus.
