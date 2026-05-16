from sqlalchemy import create_engine, text

from app.database import DATABASE_URL


PRODUCTS = [
    {
        "title": "Keyboard",
        "price": 49.99,
        "count": 12,
        "description": "Compact mechanical keyboard",
    },
    {
        "title": "Headphones",
        "price": 89.50,
        "count": 7,
        "description": "Closed-back monitoring headphones",
    },
]


def seed_products() -> None:
    connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
    engine = create_engine(DATABASE_URL, connect_args=connect_args)

    with engine.begin() as connection:
        columns = [
            row[1]
            for row in connection.execute(text("PRAGMA table_info(products)")).fetchall()
        ]
        if not columns:
            raise RuntimeError("Table 'products' does not exist. Run Alembic migrations first.")

        existing_count = connection.execute(text("SELECT COUNT(*) FROM products")).scalar_one()
        if existing_count >= len(PRODUCTS):
            print(f"Products already seeded: {existing_count}")
            return

        has_description = "description" in columns
        for product in PRODUCTS:
            if has_description:
                connection.execute(
                    text(
                        """
                        INSERT INTO products (title, price, count, description)
                        VALUES (:title, :price, :count, :description)
                        """
                    ),
                    product,
                )
            else:
                connection.execute(
                    text(
                        """
                        INSERT INTO products (title, price, count)
                        VALUES (:title, :price, :count)
                        """
                    ),
                    product,
                )
        print(f"Seeded {len(PRODUCTS)} products")


if __name__ == "__main__":
    seed_products()

