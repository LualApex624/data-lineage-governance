"""Exécute les points de contrôle (sql/controls.sql) et enregistre les anomalies dans dq_issues.

Usage :  python3 python/run_controls.py
"""
import random
from datetime import date, timedelta

from common import connect, read_blocks

SEED = 7
AS_OF = date(2026, 11, 24)       # date d'arrêté (simulée) pour le suivi des anomalies
FIRST_DETECTION_DAY = date(2026, 11, 16)

rng = random.Random(SEED)


def follow_up():
    """Simule le suivi d'une anomalie (date de détection, résolution éventuelle).

    Dans une vraie banque, ces informations viendraient d'un outil de ticketing
    (Jira, ServiceNow...). Ici elles sont tirées au hasard avec une seed fixe.
    """
    detected = FIRST_DETECTION_DAY + timedelta(days=rng.randrange(5))
    resolved = detected + timedelta(days=rng.randint(1, 6))
    if rng.random() < 0.7 and resolved <= AS_OF:
        return detected.isoformat(), "Closed", resolved.isoformat()
    return detected.isoformat(), "Open", None


def main():
    conn = connect()
    conn.executescript(dict(read_blocks("controls.sql", "step"))["issues_table"])
    owners = dict(conn.execute("SELECT layer, owner FROM ownership"))

    print(f"{'Contrôle':<8} {'Couche':<15} {'Nom':<22} Anomalies")
    print("-" * 60)
    for header, sql in read_blocks("controls.sql", "control"):
        control_point, layer, name = [part.strip() for part in header.split("|")]
        # ORDER BY pour que l'ordre (donc le tirage aléatoire) soit toujours le même
        rows = conn.execute(f"SELECT * FROM ({sql.rstrip(';')}) ORDER BY row_id, field").fetchall()
        for row_id, trade_id, field, detail in rows:
            detected, status, resolved = follow_up()
            conn.execute(
                "INSERT INTO dq_issues (control_point, control_name, layer, owner, row_id, trade_id,"
                " field, detail, detected_date, status, resolved_date)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (control_point, name, layer, owners[layer], row_id, trade_id, field, detail,
                 detected, status, resolved),
            )
        result = f"{len(rows)}" if rows else "0  (OK)"
        print(f"{control_point:<8} {layer:<15} {name:<22} {result}")

    conn.commit()
    total = conn.execute("SELECT COUNT(*) FROM dq_issues").fetchone()[0]
    print("-" * 60)
    print(f"{total} anomalies enregistrées dans la table dq_issues")
    conn.close()


if __name__ == "__main__":
    main()
