"""Validate sample daily prices and upsert them into SQLite."""
import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal
from pathlib import Path


def load(source, database):
    with source.open(newline="", encoding="utf-8") as file:
        records = []
        for row in csv.DictReader(file):
            ticker = row["ticker"].strip().upper()
            day = date.fromisoformat(row["date"]).isoformat()
            close = Decimal(row["close"])
            if not ticker or not close.is_finite() or close <= 0:
                raise ValueError(f"Invalid daily price for {ticker} on {day}")
            records.append((ticker, day, str(close)))

    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS daily_prices (
            ticker TEXT NOT NULL, trade_date TEXT NOT NULL,
            close TEXT NOT NULL, PRIMARY KEY (ticker, trade_date)
        )""")
        db.executemany("""INSERT INTO daily_prices VALUES (?, ?, ?)
            ON CONFLICT(ticker, trade_date)
            DO UPDATE SET close = excluded.close""", records)
        return db.execute("SELECT COUNT(*) FROM daily_prices").fetchone()[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("prices.csv"))
    parser.add_argument("--database", type=Path, default=Path("output/prices.sqlite"))
    args = parser.parse_args()
    print(f"Daily prices stored: {load(args.input, args.database)}")
