import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

from api import get_json


search_url = "https://openlibrary.org/search.json"

def fetch_books(query, limit):
    result = get_json(search_url,
    {
        "q" : query,
        "limit": limit,
        "fields": "key,title, author_name,first_publish_year",
    })

    books ={}

    for record in result["docs"]:
        work_id = record["key"].removeprefix("/works/")
        author = ", ".join(record.get("author_name") or []) or None
        books[work_id] = (work_id, record["title"], author, record.get("first_publish_year"))
    return list(books.values())

def save_books(db_path, books):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("""
            create table if not exists books(
            work_id text primary key not null,
            title text not null,
            author Text,
            publication_year integer)
        """)

        db.executemany("""
            insert into books (work_id, title, author, publication_year)
            VALUES (?, ?, ?, ?)
            ON conflict(work_id) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year
        """, books)

        if not books:
            return []
        placeholders = ", ".join("?" for _ in books)
        return db.execute(f"""
            select title, author, publication_year
            FROM books WHERE work_id IN ({placeholders})
            order by title COLLATE NOCASE, publication_year, work_id
        """, [book[0] for book in books]).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="the lord of the rings")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--db", type=Path, default=Path("assignment.sqlite3"))
    args = parser.parse_args()
    if not args.query.strip() or not 1 <= args.limit <= 100:
        parser.error("Enter a search term and a limit between 1 and 100.")

    try:
        books = fetch_books(args.query, args.limit)
        saved = save_books(args.db, books)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as error:
        parser.exit(1, f"Could not retrieve and save books: {error}\n")

    if not saved:
        print(f"No books found for {args.query!r}.")
        return
    print(f"Saved and read {len(saved)} books from {args.db}")
    for title, author, year in saved:
        print(f"{title} | {author or 'Unknown author'} | {year if year is not None else 'Unknown year'}")

if __name__ == "__main__":
    main()