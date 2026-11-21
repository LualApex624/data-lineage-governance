"""Construit la base lineage.db : charge le fichier source puis exécute le pipeline SQL.

Usage :  python3 python/build_pipeline.py
"""
import csv
import sqlite3

from common import DB_PATH, ROOT, read_blocks

SOURCE_CSV = ROOT / "data" / "source_trades.csv"
OWNERSHIP_CSV = ROOT / "data" / "ownership.csv"


def load_source(conn):
    """Charge le CSV dans src_trades. Une cellule vide devient NULL, row_id = n° de ligne."""
    def clean(value, cast=str):
        return cast(value) if value != "" else None

    with SOURCE_CSV.open(encoding="utf-8") as f:
        rows = [
            (i, clean(r["trade_id"]), clean(r["trade_date"]), clean(r["amount"], float),
             clean(r["currency"]), clean(r["counterparty"]), clean(r["trading_desk"]),
             clean(r["description"]))
            for i, r in enumerate(csv.DictReader(f), start=1)
        ]
    conn.executemany("INSERT INTO src_trades VALUES (?,?,?,?,?,?,?,?)", rows)


def load_ownership(conn):
    """Charge data/ownership.csv : le responsable de chaque couche."""
    with OWNERSHIP_CSV.open(encoding="utf-8") as f:
        rows = [(r["layer"], r["element"], r["owner"], r["contact"]) for r in csv.DictReader(f)]
    conn.executemany("INSERT INTO ownership VALUES (?,?,?,?)", rows)


def main():
    DB_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(DB_PATH)
    steps = dict(read_blocks("pipeline.sql", "step"))

    conn.executescript(steps["0_ownership"])
    load_ownership(conn)
    conn.executescript(steps["1_source"])
    load_source(conn)
    for name in ["2_staging_etl", "3_data_warehouse", "4_reporting"]:
        conn.executescript(steps[name])
    conn.commit()

    print("Pipeline construit :")
    for table in ["src_trades", "stg_trades", "dwh_trades", "rpt_daily_positions"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<22} {n:>4} lignes")
    conn.close()


if __name__ == "__main__":
    main()
