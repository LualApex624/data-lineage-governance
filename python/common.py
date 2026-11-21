"""Outils partagés par les scripts du projet."""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "lineage.db"
SQL_DIR = ROOT / "sql"
OUTPUT_DIR = ROOT / "outputs"


def connect():
    """Ouvre la base SQLite (créée par build_pipeline.py)."""
    if not DB_PATH.exists():
        raise SystemExit("Base introuvable : lancez d'abord  python3 python/build_pipeline.py")
    return sqlite3.connect(DB_PATH)


def read_blocks(sql_file, marker):
    """Découpe un fichier .sql en blocs nommés.

    Chaque bloc commence par une ligne '-- <marker>: <nom>' et se termine
    au marqueur suivant. Retourne une liste de (nom, requête SQL).
    """
    blocks, name, lines = [], None, []
    for line in (SQL_DIR / sql_file).read_text(encoding="utf-8").splitlines():
        if line.startswith(f"-- {marker}:"):
            if name is not None:
                blocks.append((name, "\n".join(lines).strip()))
            name, lines = line.split(":", 1)[1].strip(), []
        elif name is not None:
            lines.append(line)
    if name is not None:
        blocks.append((name, "\n".join(lines).strip()))
    return blocks
