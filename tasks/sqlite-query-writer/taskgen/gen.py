"""Writes sqlite-query-writer's files: the bookstore's SQLite database (the submission's pinned schema, with a
small shop's invented authors, books, customers and orders), one copy per case, and the verifier's copy of the
submission's query writer.

    python3 gen.py <repo root>
"""

import random
import shutil
import sqlite3
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
T = REPO / "tasks/sqlite-query-writer"
PLUGIN = REPO / "submissions/sqlite-query-writer/src/plugin"
rng = random.Random("bookstore")

AUTHORS = [("Helen Marsh", "UK"), ("Tomas Lindgren", "Sweden"), ("Priya Raman", "India"), ("Carl Whitby", "USA"),
           ("Ana Sousa", "Portugal"), ("Jim Oakley", "USA"), ("Mei Chen", "Canada"), ("Rafael Ortiz", "Mexico"),
           ("Grace Abara", None), ("Lena Vogel", "Germany"), ("Owen Price", "USA"), ("Sara Haddad", "Lebanon")]
TITLES = ["The Birdwatcher's Guide to Coastal Marshes", "A Field guide to Mushrooms", "Sourdough at Home",
          "The Quiet Harbour", "Python for Data Analysis Basics", "Guide to Northern Lakes", "Midnight in Lisbon",
          "The Complete Guide to Houseplants", "Knots and Splices", "Winter Soups", "The Hiker's Guide to the Alps",
          "Glass Houses", "Beginner's Guide to Watercolour", "The Salt Road", "Small Engines Repair Guide",
          "Letters from Kerala", "The Cartographer's Daughter", "Ultimate guide to Chess Openings", "Night Ferry",
          "The Lighthouse Keeper", "Guide to Fermentation", "Paper Moons", "A Guide for Young Astronomers",
          "The Orchard Year", "Desert Bloom", "Weekend Woodworking", "The Lost Guide", "Copper and Stone",
          "Tidal Patterns", "A Traveller's Guide to Japan", "Bread and Salt", "The Last Ferry Home",
          "Guidebook to Rome", "Clockwork Gardens", "The Red Notebook", "Mountain Weather Guide"]
FIRST = ["Alice", "Ben", "Chloe", "Dev", "Erin", "Farid", "Greta", "Hugo", "Ines", "Jonah", "Kira", "Liam",
         "Maya", "Nils", "Olga", "Paul", "Quinn", "Rosa", "Sam", "Tara"]
LAST = ["Adams", "Brook", "Costa", "Dubois", "Evans", "Fischer", "Gray", "Hale", "Ito", "Jensen", "Klein",
        "Lopez", "Moreau", "Nash", "Okoro", "Perez", "Quist", "Reyes", "Silva", "Tran"]
COUNTRIES = ["USA", "Canada", "UK", "Canada", "USA", "Germany", "Canada", "USA", "Ireland", "Canada"]
STATUSES = ["shipped", "shipped", "delivered", "pending", "cancelled", "pending", "delivered"]

db = T / "use-cases/files/bookstore.db"
db.parent.mkdir(parents=True, exist_ok=True)
db.unlink(missing_ok=True)
con = sqlite3.connect(db)
con.executescript("""
CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, author_id INTEGER REFERENCES authors(id), price REAL,
                    published_year INTEGER, stock INTEGER);
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, country TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), order_date TEXT,
                     total_amount REAL, status TEXT);
""")
con.executemany("INSERT INTO authors VALUES (?, ?, ?)", [(i, n, c) for i, (n, c) in enumerate(AUTHORS, 1)])
prices = set()
for i, title in enumerate(TITLES, 1):
    while (price := round(rng.uniform(7, 45), 2)) in prices:
        pass
    prices.add(price)
    con.execute("INSERT INTO books VALUES (?, ?, ?, ?, ?, ?)",
                (i, title, rng.randint(1, len(AUTHORS)), price, rng.randint(2012, 2025), rng.choice(
                    [0, rng.randint(3, 60), rng.randint(60, 140), 100])))
names = set()
for i in range(1, 41):
    while (name := f"{rng.choice(FIRST)} {rng.choice(LAST)}") in names:
        pass
    names.add(name)
    email = rng.choice([f"{name.split()[0].lower()}.{name.split()[1].lower()}@example.com"] * 5 + [None, None])
    con.execute("INSERT INTO customers VALUES (?, ?, ?, ?)", (i, name, email, rng.choice(COUNTRIES)))
for i in range(1, 121):
    day = f"2025-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
    con.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
                (i, rng.randint(1, 40), day, round(rng.uniform(9, 260), 2), rng.choice(STATUSES)))
# Rows on the edges the cases ask about: a lower-case "guide" at exactly $15.50 and an author whose only recent
# book is from 2020 itself.
con.execute("UPDATE books SET price = 15.5, stock = 20 WHERE id = 2")
con.execute("UPDATE books SET author_id = 5, published_year = 2020 WHERE id = 36")
con.execute("UPDATE books SET published_year = 2015 WHERE author_id = 5 AND id != 36")
con.commit()
con.close()

for case in ("001", "002", "003", "004", "005"):
    (T / f"use-cases/files/{case}").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(db, T / f"use-cases/files/{case}/bookstore.db")
db.unlink()
(T / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copyfile(PLUGIN / "write_sql_query.py", T / "verifiers/write_sql_query.py")
