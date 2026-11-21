# Étape C — Data Ownership (responsabilité des données)

## C'est quoi ?
Chaque couche de la chaîne a **un responsable identifié**. Quand une anomalie apparaît,
on sait **qui contacter** sans perdre de temps.

**Utilité** : sans propriétaire, un problème de données circule de service en service
et personne ne le corrige.

## Qui est responsable de quoi

| Couche | Élément | Responsable | Contact (fictif) |
|--------|---------|-------------|------------------|
| Source | Données de transaction | Trading Operations | trading-ops@bank.example |
| Integration | Extraction et transformation (ETL) | IT / Data Engineering | data-engineering@bank.example |
| Data Warehouse | Stockage et chargement | IT / Data Engineering | data-engineering@bank.example |
| Reporting | Reporting final | Reporting Team | reporting@bank.example |
| Controls | Contrôle qualité et KPI | Data Quality Team | data-quality@bank.example |

Version utilisable par le code : [`data/ownership.csv`](../data/ownership.csv).

> Hypothèse : l'énoncé ne cite pas le Data Warehouse, je l'ai rattaché à IT / Data Engineering
> (c'est cette équipe qui exécute le chargement).

## Comment c'est utilisé dans le projet
- La table `ownership` est chargée dans la base.
- Chaque anomalie détectée par un contrôle reçoit **automatiquement** le responsable de la couche
  où elle a été constatée (voir `python/run_controls.py`).
- `python/trace_lineage.py` indique, pour une transaction, qui contacter.

## Le rôle du Data Quality Team
Il ne corrige pas les données lui-même : il **détecte, trie, relance le propriétaire concerné
et suit les KPI**.
