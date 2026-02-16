import sqlite3
from pathlib import Path

import pandas as pd


CSV_PATH = "data/users.csv"
DB_PATH = "users.db"

REQUIRED_COLUMNS = ["name", "email", "phone", "age", "city"]


def create_users_table(conn: sqlite3.Connection) -> None:
    """Create the users table if it does not exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            age INTEGER NOT NULL,
            city TEXT NOT NULL
        )
    """)
    conn.commit()


def import_csv_to_db(csv_path: Path, db_path: Path) -> int:
    if not csv_path.exists():
        return (f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path, encoding="utf-8")
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return (f"CSV must have columns: {REQUIRED_COLUMNS}. Missing: {missing}")

    conn = sqlite3.connect(db_path)
    create_users_table(conn)

    df = df[REQUIRED_COLUMNS].copy()
    df["name"] = df["name"].astype(str).str.strip()
    df["email"] = df["email"].astype(str).str.strip()
    df["phone"] = df["phone"].astype(str).str.strip()
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["city"] = df["city"].astype(str).str.strip()

    df = df.dropna(subset=REQUIRED_COLUMNS)
    df = df[(df["name"] != "") & (df["email"] != "") & (df["phone"] != "") & (df["city"] != "")]
    df = df[df["age"].notna()].copy()
    df["age"] = df["age"].astype(int)

    df.to_sql(
        "users",
        conn,
        if_exists="append",
        index=False,
    )

    count = len(df)
    conn.commit()
    conn.close()

    return count


def main() -> None:
    count = import_csv_to_db(Path(CSV_PATH), Path(DB_PATH))
    print(f"Imported {count} rows from {CSV_PATH} into {DB_PATH}")

if __name__ == "__main__":
    main()
