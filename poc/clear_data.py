import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text


load_dotenv(Path(__file__).resolve().parent.parent / "api" / "api" / ".env")

# Child tables first, so no foreign key is broken. `user` and `alembic_version` are kept.
TABLES = ["transaction", "budget", "goals", "conversation"]


def get_engine():
    return create_engine(
        URL.create(
            "mysql+pymysql",
            username=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            host=os.environ["DB_HOST"],
            port=int(os.environ["DB_PORT"]),
            database=os.environ["DB_NAME"],
        )
    )


def clear_data():
    engine = get_engine()
    database = engine.url.database

    print(f"Database: {database} on {engine.url.host}:{engine.url.port}\n")
    with engine.connect() as connection:
        for table in TABLES:
            count = connection.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar()
            print(f"  {table}: {count} rows")

    print("\nThis deletes every row above, for all users. It cannot be undone.")
    if input(f"Type the database name ({database}) to continue: ").strip() != database:
        print("Cancelled, nothing was deleted.")
        return

    # One transaction: if any delete fails, none of them are kept
    with engine.begin() as connection:
        for table in TABLES:
            result = connection.execute(text(f"DELETE FROM `{table}`"))
            print(f"  Deleted {result.rowcount} rows from {table}")

    print("\nDone. Users were kept.")


if __name__ == "__main__":
    clear_data()
