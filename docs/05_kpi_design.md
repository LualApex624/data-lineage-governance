# Étape E — KPI Design (indicateurs de performance)

## C'est quoi ?
Des indicateurs chiffrés qui mesurent **la qualité des données** et **l'efficacité de la
gouvernance** (est-ce que les problèmes sont traités ?).

**Utilité** : donner à un manager une vision en 30 secondes, suivre l'évolution dans le temps
et savoir quelle équipe doit accélérer.

## Les 4 KPI

Définis en SQL dans [`sql/kpi.sql`](../sql/kpi.sql), calculés par `python/kpi_report.py`.

| KPI | Mesure | Calcul | Ce qu'il dit | Valeur |
|-----|--------|--------|--------------|--------|
| **Data Completeness Rate** | Qualité | champs obligatoires renseignés ÷ champs obligatoires attendus (4 × 303 lignes) | « Les données reçues sont-elles complètes ? » | 99,09 % |
| **Data Error Rate** | Qualité | lignes avec ≥ 1 anomalie ÷ lignes reçues | « Quelle part des données est fausse ? » | 12,87 % |
| **Issue Resolution Time** | Gouvernance | moyenne de (date de résolution − date de détection), anomalies résolues | « Les équipes réagissent-elles vite ? » | 3,5 jours |
| **Outstanding Issues** | Gouvernance | nombre d'anomalies au statut `Open` | « Combien de problèmes restent à traiter ? » | 16 |

Les deux premiers mesurent les **données**, les deux derniers mesurent l'**organisation**.

## Détails complémentaires
Le rapport donne aussi deux tableaux qui permettent d'agir :
- **Anomalies par responsable** : quelle équipe a le plus d'anomalies ouvertes, et à quelle vitesse elle résout ;
- **Anomalies par point de contrôle** : à quelle étape de la chaîne les problèmes apparaissent.

## Résultats (dossier [`outputs/`](../outputs))

| Fichier | Contenu |
|---------|---------|
| `kpi_report.md` | tableau de bord lisible directement sur GitHub |
| `kpi_summary.csv` | les 4 KPI |
| `kpi_by_owner.csv` | détail par responsable |
| `issues.csv` | une ligne par anomalie (exploitable en tableau croisé dynamique) |

Les CSV peuvent être importés dans **Excel ou Power BI** pour en faire un vrai tableau de bord visuel.

## Limite à connaître
Les dates de détection et de résolution des anomalies sont **simulées** (seed fixe), faute
d'outil de ticketing. Les deux premiers KPI sont, eux, calculés sur les données réelles du projet.
