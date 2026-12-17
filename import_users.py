
import argparse
from contextlib import closing
import csv
from pathlib import Path
import re
import sqlite3


EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+")


def read_users(csv_path):
    users = []
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames or []
        if not {"name", "email"}.issubset(fields) or len(set(fields)) != len(fields):
            raise ValueError("The CSV needs distinct column names including name and email.")

        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Line {reader.line_num} has the wrong number of fields.")
            name = row["name"].strip()
            email = row["email"].strip().lower()
            if not name or not EMAIL_PATTERN.fullmatch(email):
                raise ValueError(f"Line {reader.line_num} needs a name and a valid email address.")
            users.append((name, email))
    return users


def insert_users(db_path, users):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)
        cursor = db.executemany("""
            INSERT INTO users (name, email) VALUES (?, ?)
            ON CONFLICT(email) DO NOTHING
        """, users)
        return cursor.rowcount


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--db", type=Path, default=Path("assignment.sqlite3"))
    args = parser.parse_args()

    try:
        users = read_users(args.csv_path)
        added = insert_users(args.db, users)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"Import failed: {error}\n")

    print(f"Read {len(users)} rows, inserted {added}, skipped {len(users) - added} duplicate(s).")


if __name__ == "__main__":
    main()