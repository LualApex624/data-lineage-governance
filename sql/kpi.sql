-- Indicateurs (KPI) de qualité et de gouvernance des données
-- "-- kpi: <libellé> | <unité>"  : une requête qui retourne une seule valeur
-- "-- table: <titre>"            : une requête qui retourne un tableau de détail
-- Lus par python/kpi_report.py. Nécessite d'avoir lancé run_controls.py (table dq_issues).

-- kpi: Data Completeness Rate | %
-- % de champs obligatoires renseignés (4 champs critiques x nombre de lignes reçues)
SELECT ROUND(100.0 * (COUNT(trade_id) + COUNT(trade_date) + COUNT(amount) + COUNT(currency))
                   / (4.0 * COUNT(*)), 2) AS value
FROM src_trades;

-- kpi: Data Error Rate | %
-- % de lignes reçues présentant au moins une anomalie (une ligne comptée une seule fois)
SELECT ROUND(100.0 * COUNT(DISTINCT row_id) / (SELECT COUNT(*) FROM src_trades), 2) AS value
FROM dq_issues;

-- kpi: Issue Resolution Time | jours
-- Temps moyen entre la détection et la résolution, sur les anomalies résolues
SELECT ROUND(AVG(julianday(resolved_date) - julianday(detected_date)), 1) AS value
FROM dq_issues
WHERE status = 'Closed';

-- kpi: Outstanding Issues | anomalies
-- Nombre d'anomalies encore ouvertes
SELECT COUNT(*) AS value
FROM dq_issues
WHERE status = 'Open';

-- table: Anomalies par responsable
SELECT owner AS "Responsable",
       COUNT(*) AS "Anomalies",
       SUM(status = 'Open') AS "Ouvertes",
       ROUND(AVG(CASE WHEN status = 'Closed'
                      THEN julianday(resolved_date) - julianday(detected_date) END), 1) AS "Délai moyen (jours)"
FROM dq_issues
GROUP BY owner
ORDER BY COUNT(*) DESC;

-- table: Anomalies par point de contrôle
SELECT control_point AS "Point",
       control_name AS "Contrôle",
       layer AS "Couche",
       COUNT(*) AS "Anomalies"
FROM dq_issues
GROUP BY control_point, control_name, layer
ORDER BY control_point, control_name;
