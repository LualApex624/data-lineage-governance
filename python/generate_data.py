"""Génère data/source_trades.csv : les transactions du Trading System (données fictives).

Le fichier contient volontairement quelques anomalies de saisie, pour pouvoir
démontrer plus tard que les contrôles qualité les détectent.
Le tirage est fixé (seed) : on obtient toujours le même fichier.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "source_trades.csv"

SEED = 42
NB_TRADES = 300
FIRST_DAY = date(2026, 11, 16)  # 5 jours ouvrés : du 16 au 20 novembre 2026
NB_DAYS = 5

CURRENCIES = ["EUR", "USD", "GBP", "CHF"]
COUNTERPARTIES = [f"Bank {letter}" for letter in "ABCDEFGH"]
DESKS = ["Rates", "FX", "Equities"]
DESCRIPTIONS = ["Spot trade", "Forward", "Swap", "Bond purchase", "Bond sale", "Equity order"]


def build_clean_trades(rng):
    """Transactions correctes, avant injection des anomalies."""
    trades = []
    for i in range(1, NB_TRADES + 1):
        trades.append({
            "trade_id": f"TRD{i:04d}",
            "trade_date": (FIRST_DAY + timedelta(days=rng.randrange(NB_DAYS))).isoformat(),
            "amount": round(rng.uniform(10_000, 5_000_000), 2),
            "currency": rng.choice(CURRENCIES),
            "counterparty": rng.choice(COUNTERPARTIES),
            "trading_desk": rng.choice(DESKS),
            "description": rng.choice(DESCRIPTIONS),
        })
    return trades


def inject_source_errors(trades, rng):
    """Anomalies de saisie côté Trading System (responsabilité : Trading Operations)."""
    # On choisit des lignes distinctes pour chaque type d'anomalie.
    positions = rng.sample(range(len(trades)), 4 + 3 + 2 + 2 + 2 + 15)
    missing_amount, missing_currency, missing_date, missing_id, bad_currency, no_description = (
        positions[0:4], positions[4:7], positions[7:9], positions[9:11], positions[11:13], positions[13:]
    )

    for i in missing_amount:
        trades[i]["amount"] = ""
    for i in missing_currency:
        trades[i]["currency"] = ""
    for i in missing_date:
        trades[i]["trade_date"] = ""
    for i in missing_id:
        trades[i]["trade_id"] = ""
    for i, wrong_code in zip(bad_currency, ["EUU", "US$"]):
        trades[i]["currency"] = wrong_code
    for i in no_description:  # champ NON critique : n'aura aucun impact
        trades[i]["description"] = ""

    # 3 doublons : la même transaction est envoyée deux fois
    for i in rng.sample([p for p in range(len(trades)) if p not in positions], 3):
        trades.append(dict(trades[i]))
    return trades


def main():
    rng = random.Random(SEED)
    trades = inject_source_errors(build_clean_trades(rng), rng)

    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(trades[0].keys()))
        writer.writeheader()
        writer.writerows(trades)
    print(f"{len(trades)} transactions écrites dans {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
