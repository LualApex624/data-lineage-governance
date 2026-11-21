"""Calcule les KPI (sql/kpi.sql) et produit les fichiers du dossier outputs/.

Usage :  python3 python/kpi_report.py
Sorties : outputs/kpi_report.md   rapport lisible (tableau de bord texte)
          outputs/kpi_summary.csv les 4 KPI (pour Excel / Power BI)
          outputs/kpi_by_owner.csv, outputs/issues.csv  détail exploitable en tableau croisé
"""
import csv

from common import AS_OF, OUTPUT_DIR, connect, read_blocks


def markdown_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join("" if v is None else str(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def write_csv(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def main():
    conn = connect()
    OUTPUT_DIR.mkdir(exist_ok=True)

    kpis = []
    for header, sql in read_blocks("kpi.sql", "kpi"):
        label, unit = [part.strip() for part in header.split("|")]
        kpis.append((label, conn.execute(sql).fetchone()[0], unit))

    report = [
        "# Tableau de bord — Qualité & gouvernance des données",
        "",
        f"Situation au {AS_OF.isoformat()} (suivi des anomalies simulé). "
        "Périmètre : reporting quotidien des positions, 16 au 20 novembre 2026.",
        "",
        "## KPI",
        "",
        markdown_table(["KPI", "Valeur", "Unité"], kpis),
    ]
    write_csv(OUTPUT_DIR / "kpi_summary.csv", ["kpi", "value", "unit"], kpis)

    for header, sql in read_blocks("kpi.sql", "table"):
        cursor = conn.execute(sql)
        headers = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        report += ["", f"## {header}", "", markdown_table(headers, rows)]
        if header == "Anomalies par responsable":
            write_csv(OUTPUT_DIR / "kpi_by_owner.csv", headers, rows)

    cursor = conn.execute(
        "SELECT issue_id, control_point, control_name, layer, owner, row_id, trade_id, field, detail,"
        " detected_date, status, resolved_date FROM dq_issues ORDER BY issue_id")
    write_csv(OUTPUT_DIR / "issues.csv", [d[0] for d in cursor.description], cursor.fetchall())

    (OUTPUT_DIR / "kpi_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print(f"\nFichiers écrits dans {OUTPUT_DIR.name}/")


if __name__ == "__main__":
    main()
