from sqlalchemy import create_engine, text

from app.database import DATABASE_URL


def check_products() -> None:
    connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
    engine = create_engine(DATABASE_URL, connect_args=connect_args)

    with engine.connect() as connection:
        columns = [
            row[1]
            for row in connection.execute(text("PRAGMA table_info(products)")).fetchall()
        ]
        rows = connection.execute(text("SELECT * FROM products ORDER BY id")).mappings().all()

    print("products columns:", ", ".join(columns))
    print("products rows:")
    for row in rows:
        print(dict(row))


if __name__ == "__main__":
    check_products()

