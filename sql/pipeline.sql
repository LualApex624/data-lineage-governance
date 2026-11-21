-- Pipeline simulé : Source -> Integration (ETL) -> Data Warehouse -> Reporting
-- Chaque bloc "-- step: <nom>" est exécuté dans l'ordre par python/build_pipeline.py.
--
-- NB : l'ETL et le chargement contiennent VOLONTAIREMENT deux bugs et un comportement
-- risqué. Ils servent à montrer que les points de contrôle les détectent.

-- step: 0_ownership
-- Gouvernance : qui est responsable de chaque couche (chargée depuis data/ownership.csv).
DROP TABLE IF EXISTS ownership;
CREATE TABLE ownership (
    layer   TEXT PRIMARY KEY,
    element TEXT,
    owner   TEXT,
    contact TEXT
);

-- step: 1_source
-- Couche 1 : copie fidèle de ce que le Trading System envoie.
-- row_id = clé technique de lineage (numéro de ligne du fichier), conservée dans toutes les couches.
DROP TABLE IF EXISTS src_trades;
CREATE TABLE src_trades (
    row_id       INTEGER PRIMARY KEY,
    trade_id     TEXT,
    trade_date   TEXT,
    amount       REAL,
    currency     TEXT,
    counterparty TEXT,
    trading_desk TEXT,
    description  TEXT
);

-- step: 2_staging_etl
-- Couche 2 : transformation ETL. En théorie, amount et currency ne doivent PAS être modifiés.
DROP TABLE IF EXISTS stg_trades;
CREATE TABLE stg_trades AS
SELECT
    row_id,
    trade_id,
    trade_date,
    -- BUG ETL n°1 : erreur d'unité (centimes au lieu d'unités) pour une contrepartie / devise
    CASE WHEN counterparty = 'Bank D' AND currency = 'USD'
         THEN amount * 100 ELSE amount END AS amount,
    -- BUG ETL n°2 : mauvais mapping de devise (CHF transformé en EUR) pour une contrepartie
    CASE WHEN counterparty = 'Bank F' AND currency = 'CHF'
         THEN 'EUR' ELSE currency END AS currency,
    counterparty,
    trading_desk,
    description
FROM src_trades;

-- step: 3_data_warehouse
-- Couche 3 : chargement. Comportement risqué : les lignes sans date sont rejetées EN SILENCE
-- (contrainte NOT NULL sur trade_date), sans alerte pour personne.
DROP TABLE IF EXISTS dwh_trades;
CREATE TABLE dwh_trades AS
SELECT *
FROM stg_trades
WHERE trade_date IS NOT NULL;

-- step: 4_reporting
-- Couche 4 : le reporting quotidien des positions, par date et par devise.
DROP TABLE IF EXISTS rpt_daily_positions;
CREATE TABLE rpt_daily_positions AS
SELECT
    trade_date,
    currency,
    COUNT(*)              AS nb_trades,
    ROUND(SUM(amount), 2) AS total_amount
FROM dwh_trades
GROUP BY trade_date, currency
ORDER BY trade_date, currency;
