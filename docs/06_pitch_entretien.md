# Présenter ce projet en entretien (Data Analyst — GMO)

## Le pitch en 30 secondes
« J'ai simulé la chaîne du reporting quotidien de positions d'une banque : Trading System,
ETL, Data Warehouse, Reporting. J'y ai injecté des erreurs réalistes, puis j'ai documenté le
lineage, identifié les champs critiques, attribué un responsable à chaque couche et placé des
contrôles SQL à trois endroits de la chaîne. Je mesure le tout avec quatre KPI.
Je peux prendre n'importe quelle transaction fausse du reporting et remonter jusqu'à l'étape
qui a introduit l'erreur, puis dire quelle équipe contacter. »

## Ce que le projet démontre
- Je comprends **comment les données circulent** dans un système d'information bancaire.
- Je sais **prioriser** : tous les champs ne méritent pas le même contrôle.
- Je sais **responsabiliser** : une donnée sans propriétaire n'est jamais corrigée.
- Je sais écrire du **SQL** (jointures, fenêtres, agrégats) et l'orchestrer en **Python**.
- Je sais **mesurer** la qualité et la gouvernance avec des KPI parlants.

## Questions probables, réponses courtes

| Question | Réponse |
|----------|---------|
| C'est quoi le data lineage ? | Le parcours documenté d'une donnée, de sa source au reporting. Il permet de localiser l'origine d'une erreur. |
| Pourquoi des points de contrôle à plusieurs endroits ? | Pour détecter l'erreur au plus tôt, et savoir quelle équipe est concernée. Un seul contrôle en fin de chaîne dit qu'il y a un problème, pas où. |
| Différence avec le projet Data Quality ? | Data Quality vérifie que les données sont correctes. Ici, je documente leur parcours et les responsabilités. |
| Comment as-tu choisi les champs critiques ? | Ceux dont une erreur fausse directement la valorisation ou le reporting : identifiant, date, montant, devise. |
| Quel est le résultat qui t'a le plus appris ? | Le bug ETL sur les montants : correct à la source, faux après transformation. Sans CP2, le total USD du rapport aurait été environ 14 fois trop élevé sans que personne ne le voie. |
| Que ferais-tu avec plus de temps ? | Un tableau de bord Power BI à partir des CSV, l'historique des KPI jour par jour, davantage de contrôles métier. |

## Honnêteté sur les limites
Données fictives, erreurs injectées, suivi des anomalies simulé : c'est un cas d'étude, pas un
système en production. Le dire clairement est un point positif.
