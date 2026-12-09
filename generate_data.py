"""Generate synthetic retail orders using a reproducible, ChatGPT-written script."""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

REGIONS = ["North", "South", "East", "West"]
PRODUCTS = {
    "Electronics": [("Headphones", 49.90), ("Keyboard", 69.90), ("Mouse", 29.90)],
    "Clothing": [("T-shirt", 19.90), ("Jeans", 49.90), ("Hoodie", 39.90)],
    "Home & Living": [("Lamp", 34.90), ("Cushion", 14.90), ("Blanket", 29.90)],
    "Beauty": [("Shampoo", 8.90), ("Face Cream", 19.90), ("Perfume", 39.90)],
    "Sports": [("Yoga Mat", 24.90), ("Water Bottle", 12.90), ("Dumbbell", 29.90)],
}


def generate(end_date):
    rng = random.Random(42)
    rows = []
    for offset in range(29, -1, -1):
        day = end_date - timedelta(days=offset)
        # Every day contains every region/category combination, plus extra orders.
        combinations = [(r, c) for r in REGIONS for c in PRODUCTS]
        combinations += [(rng.choice(REGIONS), rng.choice(list(PRODUCTS)))
                         for _ in range(rng.randint(3, 12))]
        rng.shuffle(combinations)
        for region, category in combinations:
            product, price = rng.choice(PRODUCTS[category])
            quantity = rng.choices([1, 2, 3], weights=[70, 25, 5])[0]
            rows.append({
                "order_id": f"ORD-{len(rows) + 1:04d}",
                "date": day.isoformat(),
                "region": region,
                "category": category,
                "product": product,
                "quantity": quantity,
                "unit_price": f"{price:.2f}",
                "revenue": f"{quantity * price:.2f}",
            })
    path = Path(__file__).with_name("sales_data.csv")
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Created {len(rows)} synthetic orders in {path.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--end-date", type=date.fromisoformat,
                        default=date.today() - timedelta(days=1))
    generate(parser.parse_args().end_date)
