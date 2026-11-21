# Tableau de bord — Qualité & gouvernance des données

Situation au 2026-11-24 (suivi des anomalies simulé). Périmètre : reporting quotidien des positions, 16 au 20 novembre 2026.

## KPI

| KPI | Valeur | Unité |
|---|---|---|
| Data Completeness Rate | 99.09 | % |
| Data Error Rate | 12.87 | % |
| Issue Resolution Time | 3.5 | jours |
| Outstanding Issues | 16 | anomalies |

## Anomalies par responsable

| Responsable | Anomalies | Ouvertes | Délai moyen (jours) |
|---|---|---|---|
| IT / Data Engineering | 26 | 12 | 3.8 |
| Trading Operations | 16 | 4 | 3.3 |

## Anomalies par point de contrôle

| Point | Contrôle | Couche | Anomalies |
|---|---|---|---|
| CP1 | duplicate_trade_id | Source | 3 |
| CP1 | mandatory_fields | Source | 11 |
| CP1 | valid_currency | Source | 2 |
| CP2 | amount_unchanged | Integration | 9 |
| CP2 | currency_unchanged | Integration | 15 |
| CP3 | no_lost_rows | Data Warehouse | 2 |
