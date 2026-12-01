"""
Generiert einen realistischen, absichtlich 'schmutzigen' E-Commerce-Datensatz als CSV-Datei. 
Der Datensatz enthält  Fehler und Inkonsistenzen , um die Herausforderungen der Datenbereinigung 
und -analyse zu simulieren.

Nutzung:
    python generate_sample_data.py  --rows <number> --seed <number> --out <output_file>
"""

import argparse
import random
from datetime import date, timedelta
from pathlib import Path
import pandas as pd

REGIONS = ['Nord', 'Süd', 'Ost', 'West']
CATEGORIES = {
    "Elektronik": {
        "Laptops": (800,1500),
        "Smartphones": (500,1200),
        "Monitore": (150,400),
        "Zubehör": (20,100)
    },
    "Bürobedarf": {
        "Stifte": (1,5),
        "Papier": (5,25),
        "Ordner": (4,13),
        "Zubehör": (2,15)
    },
    "Möbel": {
        "Stühle": (80,300),
        "Tische": (150,600),
        "Regale": (100,400),
        "Schreibtische": (300,700)
    },
}

FIRST_NAMES = [
    "Alice", "Bob", "Clara", "David", "Emma", "Frank", "Grace", "Hannah",
     "Ian", "Julia", "Kevin", "Laura", "Michael", "Nina", "Oliver", "Paula", 
     "Quentin", "Rita", "Stefan", "Tina", "Uwe", "Vera", "Walter", "Xenia", "Yannick", "Zoe"
]

LAST_NAMES = [
    "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner", "Becker", "Hoffmann", "Schäfer",
    "Koch", "Bauer", "Richter", "Klein", "Wolf", "Schröder", "Neumann", "Schwarz", "Zimmermann", "Braun",
    "Krüger", "Hofmann", "Hartmann", "Lange", "Schmitt", "Werner", "Krause", "Meier", "Lehmann", "Schmid"
]

def _random_customer() -> str:
    """Generiert einen zufälligen Kundennamen."""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    return f"{first_name} {last_name}"

def _random_category() -> tuple[str, str]:
    """Wählt zufällig eine Kategorie und Unterkategorie aus."""
    category = random.choice(list(CATEGORIES.keys()))
    subcategory = random.choice(list(CATEGORIES[category].keys()))
    return category, subcategory

def _random_price(category: str, subcategory: str) -> float:
    """Generiert einen zufälligen Preis basierend auf der Kategorie und Unterkategorie."""
    price_range = CATEGORIES[category][subcategory]
    return round(random.uniform(*price_range), 2)

def _maybe_dirty_date(d: date) -> str:
    """Fügt absichtlich Fehler in das Datumsformat ein."""
    fmt = random.choices(
        ["iso", "de", "us", "iso"],
        weights=[0.85, 0.07, 0.07, 0.01],
    )[0]
    if fmt == "iso":
        return d.isoformat()
    if fmt == "de":
        return d.strftime("%d.%m.%Y")
    if fmt == "us":
        return d.strftime("%m/%d/%Y")
    return "invalid-date"

def _maybe_dirty_name(name: str) -> str:
    """Leerzeichen, leere Namen oder Whitespace-Artefakte."""
    r = random.random()
    if r < 0.02:
        return ""                       # fehlender Name
    if r < 0.05:
        return f"  {name}  "            # Whitespace
    return name

def _maybe_dirty_price(price: float) -> object:
    """Manchmal deutscher Währungsstring statt float."""
    if random.random() < 0.03:
        return f"{price:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
    return price

def generate(rows: int, seed: int = None) -> pd.DataFrame:
    """Generiert einen DataFrame mit zufälligen E-Commerce-Daten."""
    if seed is not None:
        random.seed(seed)
    start = date(2025,1,1)
    data = []
    next_id = 1001

    for _ in range(rows):
        day_offsert = random.randint(0, 364)
        order_date = start + timedelta(days=day_offsert)
        cat, subcat = _random_category()
        price = _random_price(cat, subcat)
        qty = random.randint(1, 20)
        discount = random.choices(
            [0.0, 0.05, 0.1, 0.15, 0.2],
            weights=[0.55, 0.2, 0.15, 0.06, 0.04],
        )[0]
        revenue = round(price * qty * (1 - discount), 2)
        customer_name = _maybe_dirty_name(_random_customer())
        region = random.choice(REGIONS)
        

        data.append({
            "OrderID": next_id,
            "OrderDate": _maybe_dirty_date(order_date),
            "CustomerName": customer_name,
            "Region": region,
            "Category": cat,
            "Subcategory": subcat,
            "Quantity": qty,
            "unitPrice": _maybe_dirty_price(price),
            "Discount": discount,
            "Revenue": revenue
        })
        next_id += 1

    df = pd.DataFrame(data)

    # Duplikate absichtlich einfügen
    n_dupes = max(1, rows // 100)  # 1% Duplikate
    dupes = df.sample(n=n_dupes, random_state=seed)
    df = pd.concat([df, dupes], ignore_index=True)

    # Negative Mengen (Retouren)
    ret_seed = None if seed is None else seed + 1
    shuffle_seed = None if seed is None else seed + 2
    ret_idx = df.sample(n=n_dupes, random_state=ret_seed)
    df.loc[ret_idx.index, "Quantity"]  = -df.loc[ret_idx.index, "Quantity"].abs()

    return df.sample(frac=1, random_state=shuffle_seed).reset_index(drop=True)  # Shuffle rows

def main() -> None:
    parser = argparse.ArgumentParser(description="Generiert einen realistischen, absichtlich 'schmutzigen' E-Commerce-Datensatz als CSV-Datei.")
    parser.add_argument("--rows", type=int, default=5000, help="Anzahl der zu generierenden Zeilen (Standard: 5000)")
    parser.add_argument("--seed", type=int, default=42, help="Zufallsgenerator-Seed für Reproduzierbarkeit (Standard: 42)")
    parser.add_argument("--out", type=Path, default=Path("data/raw/sample_data.csv"), help="Name der Ausgabedatei (Standard: sample_data.csv)")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)  # Sicherstellen, dass das Verzeichnis existiert
    
    df = generate(rows=args.rows, seed=args.seed)
    df.to_csv(args.out, index=False)
    print(f"Datensatz mit {args.rows} Zeilen wurde in '{args.out}' gespeichert.")

if __name__ == "__main__":
    main()