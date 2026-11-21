-- Points de contrôle qualité (Control Points)
-- Chaque contrôle est une requête qui retourne UNE LIGNE PAR ANOMALIE, avec les colonnes :
--   row_id, trade_id, field, detail
-- L'en-tête "-- control: <point> | <couche> | <nom>" indique où le contrôle s'exécute dans la chaîne
-- (CP1 = réception, CP2 = après transformation, CP3 = avant reporting).

-- step: issues_table
-- Journal des anomalies détectées : alimenté par python/run_controls.py
DROP TABLE IF EXISTS dq_issues;
CREATE TABLE dq_issues (
    issue_id      INTEGER PRIMARY KEY,
    control_point TEXT,   -- CP1 / CP2 / CP3
    control_name  TEXT,
    layer         TEXT,   -- couche où l'anomalie est constatée
    owner         TEXT,   -- responsable à contacter (table ownership)
    row_id        INTEGER,
    trade_id      TEXT,
    field         TEXT,
    detail        TEXT,
    detected_date TEXT,
    status        TEXT,   -- Open / Closed
    resolved_date TEXT
);

-- control: CP1 | Source | mandatory_fields
-- À la réception : les 4 champs critiques doivent être renseignés.
SELECT row_id, trade_id, 'trade_id' AS field, 'Champ obligatoire manquant' AS detail
FROM src_trades WHERE trade_id IS NULL
UNION ALL
SELECT row_id, trade_id, 'trade_date', 'Champ obligatoire manquant'
FROM src_trades WHERE trade_date IS NULL
UNION ALL
SELECT row_id, trade_id, 'amount', 'Champ obligatoire manquant'
FROM src_trades WHERE amount IS NULL
UNION ALL
SELECT row_id, trade_id, 'currency', 'Champ obligatoire manquant'
FROM src_trades WHERE currency IS NULL;

-- control: CP1 | Source | duplicate_trade_id
-- À la réception : un trade_id ne doit apparaître qu'une fois (on signale les occurrences suivantes).
SELECT row_id, trade_id, 'trade_id' AS field,
       'Doublon : trade_id déjà reçu à la ligne ' || first_row AS detail
FROM (
    SELECT row_id, trade_id, MIN(row_id) OVER (PARTITION BY trade_id) AS first_row
    FROM src_trades
    WHERE trade_id IS NOT NULL
)
WHERE row_id > first_row;

-- control: CP1 | Source | valid_currency
-- À la réception : la devise doit faire partie de la liste de référence.
SELECT row_id, trade_id, 'currency' AS field,
       'Code devise inconnu : ' || currency AS detail
FROM src_trades
WHERE currency IS NOT NULL
  AND currency NOT IN ('EUR', 'USD', 'GBP', 'CHF');

-- control: CP2 | Integration | amount_unchanged
-- Après transformation : le montant ne doit pas avoir été altéré par l'ETL.
SELECT s.row_id, s.trade_id, 'amount' AS field,
       'Montant altéré par l''ETL : ' || s.amount || ' -> ' || t.amount AS detail
FROM src_trades s
JOIN stg_trades t ON t.row_id = s.row_id
WHERE ABS(s.amount - t.amount) > 0.005;

-- control: CP2 | Integration | currency_unchanged
-- Après transformation : la devise ne doit pas avoir été modifiée par l'ETL.
SELECT s.row_id, s.trade_id, 'currency' AS field,
       'Devise altérée par l''ETL : ' || s.currency || ' -> ' || t.currency AS detail
FROM src_trades s
JOIN stg_trades t ON t.row_id = s.row_id
WHERE s.currency IS NOT NULL
  AND s.currency IS NOT t.currency;

-- control: CP3 | Data Warehouse | no_lost_rows
-- Avant reporting : toute ligne du staging doit avoir été chargée dans le DWH.
SELECT t.row_id, t.trade_id, 'row' AS field,
       'Ligne présente en staging mais absente du DWH' AS detail
FROM stg_trades t
LEFT JOIN dwh_trades d ON d.row_id = t.row_id
WHERE d.row_id IS NULL;

-- control: CP3 | Reporting | report_matches_dwh
-- Avant reporting : les totaux du rapport doivent égaler ceux recalculés depuis le DWH.
SELECT NULL AS row_id, NULL AS trade_id, 'total_amount' AS field,
       'Écart reporting / DWH pour ' || d.trade_date || ' ' || IFNULL(d.currency, '(devise vide)') AS detail
FROM (
    SELECT trade_date, currency, ROUND(SUM(amount), 2) AS total
    FROM dwh_trades
    GROUP BY trade_date, currency
) d
LEFT JOIN rpt_daily_positions r
       ON r.trade_date IS d.trade_date AND r.currency IS d.currency
WHERE r.total_amount IS NOT d.total;
