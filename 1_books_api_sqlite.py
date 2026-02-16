"""
Task 1: Fetch books from external REST API, store in SQLite, and display the data.
Uses Open Library Search API (returns title, author, publication year).
"""

import sqlite3
import requests


API_URL = "http://127.0.0.1:8000/books"
DB_PATH = "books.db"


def fetch_books() -> list[dict]:
    resp = requests.get(API_URL,  timeout=10)
    data = resp.json()
    books = []
    for doc in data.get("docs", []):
        title = doc.get("title", "")
        author = doc.get("author_name", "")
        year = doc.get("first_publish_year", 0)
        books.append({"title": title, "author": author, "publication_year": year})

    return books


def create_books_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER
        )
    """)
    conn.commit()


def store_books(conn: sqlite3.Connection, books: list[dict]) -> None:
    book_tuples = [
        (book["title"], book["author"], book["publication_year"])
        for book in books
    ]
    conn.executemany(
        "INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        book_tuples,
    )
    conn.commit()

def delete_books(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM books")
    conn.commit()


def display_books(conn: sqlite3.Connection) -> None:
    cur = conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY id"
    )
    rows = cur.fetchall()
    if not rows:
        print("No books in database.")
        return
        
    print("--- Books in database ---")
    print(f"{'ID':<5} {'Title':<40} {'Author':<25} {'Year'}")
    print("-" * 80)
    for row in rows:
        rid, title, author, year = row
        year_str = str(year) if year else "N/A"
        print(f"{rid:<5} {title[:38]:<40} {author[:23]:<25} {year_str}")


def main():
    books = fetch_books()
    print(f"Fetched {len(books)} books.")

    conn = sqlite3.connect(DB_PATH)
    create_books_table(conn)
    store_books(conn, books)
    display_books(conn)

    conn.close()

    print("\nDone. Data stored in", DB_PATH)


if __name__ == "__main__":
    main()
