from backend.collector import collect_products
from backend.db import init_db, replace_products


def main():
    init_db()
    collected_at, products = collect_products(limit=5)
    replace_products(collected_at, products)
    print(f"Collected {len(products)} Dell products at {collected_at}")


if __name__ == "__main__":
    main()
