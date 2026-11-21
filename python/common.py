"""Outils partagés par les scripts du projet."""
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "lineage.db"
SQL_DIR = ROOT / "sql"
OUTPUT_DIR = ROOT / "outputs"

AS_OF = date(2026, 11, 24)  # date d'arrêté (simulée) pour le suivi des anomalies et les KPI


def connect():
    """Ouvre la base SQLite (créée par build_pipeline.py)."""
    if not DB_PATH.exists():
        raise SystemExit("Base introuvable : lancez d'abord  python3 python/build_pipeline.py")
    return sqlite3.connect(DB_PATH)


MARKERS = ("step", "control", "kpi", "table")  # types d'en-têtes reconnus dans les fichiers .sql


def read_blocks(sql_file, marker):
    """Extrait d'un fichier .sql les blocs dont l'en-tête est '-- <marker>: <nom>'.

    Un bloc se termine à l'en-tête suivant (quel que soit son type).
    Retourne une liste de (nom, requête SQL).
    """
    blocks, name, lines = [], None, []
    for line in (SQL_DIR / sql_file).read_text(encoding="utf-8").splitlines():
        is_header = any(line.startswith(f"-- {m}:") for m in MARKERS)
        if is_header:
            if name is not None:
                blocks.append((name, "\n".join(lines).strip()))
            name = line.split(":", 1)[1].strip() if line.startswith(f"-- {marker}:") else None
            lines = []
        elif name is not None:
            lines.append(line)
    if name is not None:
        blocks.append((name, "\n".join(lines).strip()))
    return blocks
