# Data Lineage & Governance — Portfolio Case Study

**SQL · Python · SQLite** — Projet de gouvernance des données pour le reporting quotidien
des positions financières d'une banque (données fictives).

> **Question centrale** : d'où viennent les données, comment circulent-elles, et **qui est
> responsable de leur fiabilité** à chaque étape ?
>
> Différence avec un projet de *Data Quality* classique : on ne se contente pas de vérifier que
> les données sont correctes, on documente leur **parcours** et on **attribue les responsabilités**.

## Le projet en 30 secondes

```mermaid
flowchart LR
    S["Source<br/>Trading System"] -->|CP1| E["Integration<br/>ETL"] -->|CP2| D["Data Warehouse"] -->|CP3| R["Reporting"]
```

Une chaîne de 4 couches est simulée en SQL. Elle contient **volontairement** des erreurs
(saisie, bug ETL, chargement). Des **points de contrôle** (CP1, CP2, CP3) les détectent,
chaque anomalie est attribuée au **bon responsable**, et des **KPI** mesurent le tout.

## Les 5 étapes : ce qu'on fait et à quoi ça sert

| Étape | Ce qu'on fait | À quoi ça sert | Détail |
|-------|---------------|----------------|--------|
| **A. Data Lineage** | Documenter le parcours Source → ETL → DWH → Reporting | Remonter la chaîne pour trouver **où** une erreur est apparue | [docs/01](docs/01_data_lineage.md) |
| **B. Critical Fields** | Classer les champs par importance (`trade_id`, `trade_date`, `amount`, `currency` = critiques) | Concentrer les contrôles sur ce qui fausse vraiment le reporting | [docs/02](docs/02_critical_fields.md) |
| **C. Data Ownership** | Attribuer un responsable à chaque couche | Savoir **qui contacter** quand un problème apparaît | [docs/03](docs/03_data_ownership.md) |
| **D. Control Points** | Placer 7 contrôles SQL à 3 endroits de la chaîne | Détecter les problèmes **le plus tôt possible** | [docs/04](docs/04_control_points.md) |
| **E. KPI Design** | Calculer 4 indicateurs qualité et gouvernance | Piloter : les données sont-elles fiables, les problèmes sont-ils traités ? | [docs/05](docs/05_kpi_design.md) |

## Lancer le projet
Prérequis : Python 3 (aucune bibliothèque à installer, SQLite est inclus dans Python).

```bash
python3 python/generate_data.py    # (facultatif) régénère data/source_trades.csv
python3 python/build_pipeline.py   # construit la chaîne Source -> ETL -> DWH -> Reporting
python3 python/run_controls.py     # exécute les points de contrôle, remplit dq_issues
python3 python/kpi_report.py       # calcule les KPI, écrit le dossier outputs/
```

Puis, pour la démonstration de lineage :

```bash
python3 python/trace_lineage.py            # liste des transactions à essayer
python3 python/trace_lineage.py TRD0005    # remonte la chaîne d'une transaction
```

## Exemple : remonter la chaîne d'une erreur

```text
=== Transaction TRD0005  (row_id 5) ===
Couche                   trade_date               amount currency   Constat
1. Source                2026-11-19         1,707,850.08 USD        référence
2. Integration (ETL)     2026-11-19       170,785,008.00 USD        modifié : amount
3. Data Warehouse        2026-11-19       170,785,008.00 USD        modifié : amount

CONCLUSION : le problème apparaît dès la couche « Integration ».
             À contacter : IT / Data Engineering (data-engineering@bank.example)
```

Le montant est correct à la source, **faux dès l'ETL** : ce n'est donc pas à Trading Operations
de corriger, mais à IT / Data Engineering.

## Résultats

| KPI | Valeur |
|-----|--------|
| Data Completeness Rate | 99,09 % |
| Data Error Rate | 12,87 % |
| Issue Resolution Time | 3,5 jours |
| Outstanding Issues | 16 |

303 transactions reçues, 42 anomalies détectées. Rapport complet : [outputs/kpi_report.md](outputs/kpi_report.md).

## Structure du dépôt

```text
data/      données d'entrée : transactions source, champs critiques, responsables, mapping de lineage
sql/       pipeline.sql (chaîne), controls.sql (7 contrôles), kpi.sql (indicateurs)
python/    scripts qui orchestrent le SQL (build, contrôles, KPI, trace de lineage)
docs/      une page par étape (A à E) + préparation d'entretien
outputs/   résultats : rapport KPI et CSV exploitables dans Excel / Power BI
```

## Limites et pistes d'amélioration
- Les données sont **fictives** et les erreurs **injectées volontairement** pour la démonstration.
- Le suivi des anomalies (dates de détection et de résolution) est **simulé** ; en entreprise il
  viendrait d'un outil de ticketing.
- Pistes : tableau de bord Power BI à partir des CSV, historique des KPI jour après jour,
  contrôles de cohérence supplémentaires (contrepartie, desk).
