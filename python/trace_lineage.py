"""Remonte la chaîne de lineage d'une transaction : où l'erreur est-elle apparue, qui contacter ?

Usage :
    python3 python/trace_lineage.py             # liste des transactions à anomalie (pour essayer)
    python3 python/trace_lineage.py TRD0005     # par trade_id
    python3 python/trace_lineage.py 5           # par row_id (utile quand le trade_id est vide)

Nécessite d'avoir lancé build_pipeline.py puis run_controls.py.
"""
import sys

from common import connect

LAYERS = [
    ("1. Source", "src_trades"),
    ("2. Integration (ETL)", "stg_trades"),
    ("3. Data Warehouse", "dwh_trades"),
]


def fmt(value):
    if value is None:
        return "(vide)"
    return f"{value:,.2f}" if isinstance(value, float) else str(value)


def list_examples(conn):
    """Un exemple par contrôle, pour savoir quoi essayer."""
    print(__doc__)
    print("Exemples de transactions avec anomalie :")
    rows = conn.execute(
        "SELECT control_name, MIN(row_id), trade_id FROM dq_issues WHERE row_id IS NOT NULL"
        " GROUP BY control_name ORDER BY control_point, control_name"
    ).fetchall()
    for control_name, row_id, trade_id in rows:
        print(f"  {control_name:<20} -> python3 python/trace_lineage.py {trade_id or row_id}")


def trace_row(conn, row_id):
    source = conn.execute(
        "SELECT trade_id, trade_date, amount, currency FROM src_trades WHERE row_id = ?", (row_id,)
    ).fetchone()
    print(f"\n=== Transaction {source[0] or '(trade_id vide)'}  (row_id {row_id}) ===")
    print(f"{'Couche':<24} {'trade_date':<12} {'amount':>18} {'currency':<10} Constat")
    print("-" * 85)

    reference = source[1:]  # (trade_date, amount, currency) tels qu'ils arrivent de la source
    for label, table in LAYERS:
        row = conn.execute(
            f"SELECT trade_date, amount, currency FROM {table} WHERE row_id = ?", (row_id,)
        ).fetchone()
        if row is None:
            print(f"{label:<24} {'-':<12} {'-':>18} {'-':<10} ABSENTE de cette couche")
            continue
        changed = [name for name, a, b in zip(("date", "amount", "currency"), reference, row) if a != b]
        verdict = "référence" if table == "src_trades" else (
            "modifié : " + ", ".join(changed) if changed else "identique à la source")
        print(f"{label:<24} {fmt(row[0]):<12} {fmt(row[1]):>18} {fmt(row[2]):<10} {verdict}")

    dwh = conn.execute("SELECT trade_date, currency FROM dwh_trades WHERE row_id = ?", (row_id,)).fetchone()
    if dwh:
        nb, total = conn.execute(
            "SELECT nb_trades, total_amount FROM rpt_daily_positions WHERE trade_date IS ? AND currency IS ?", dwh
        ).fetchone()
        print(f"{'4. Reporting':<24} la transaction compte dans : {dwh[0]} / {fmt(dwh[1])} "
              f"= {nb} trades, total {fmt(total)}")

    issues = conn.execute(
        "SELECT i.control_point, i.control_name, i.detail, i.layer, i.owner, o.contact"
        " FROM dq_issues i JOIN ownership o ON o.layer = i.layer"
        " WHERE i.row_id = ? ORDER BY i.control_point, i.issue_id", (row_id,)
    ).fetchall()
    print("\nAnomalies détectées :")
    if not issues:
        print("  aucune")
        return
    for control_point, name, detail, layer, owner, _ in issues:
        print(f"  [{control_point}] {name}: {detail}  -> {owner}")
    first = issues[0]  # le contrôle le plus en amont
    print(f"\nCONCLUSION : le problème apparaît dès la couche « {first[3]} ».")
    print(f"             À contacter : {first[4]} ({first[5]})")


def main():
    conn = connect()
    if len(sys.argv) < 2:
        list_examples(conn)
        return

    key = sys.argv[1]
    if key.isdigit():
        row_ids = [int(key)]
    else:
        row_ids = [r[0] for r in conn.execute(
            "SELECT row_id FROM src_trades WHERE trade_id = ? ORDER BY row_id", (key,))]
    if not row_ids:
        raise SystemExit(f"Transaction introuvable : {key}")
    for row_id in row_ids:
        trace_row(conn, row_id)


if __name__ == "__main__":
    main()
