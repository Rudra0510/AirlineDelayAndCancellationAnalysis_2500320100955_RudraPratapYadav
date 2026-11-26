from pathlib import Path
import re
import sqlite3
import pandas as pd

SCHEMA_PATH = Path("sql/schema.sql")
QUERIES_PATH = Path("sql/queries.sql")
CLEAN_DIR = Path("data/clean")
DB_PATH = Path("data/airline_analytics.db")
OUT_DIR = Path("reports/sql_outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Load order respects foreign-key dependencies (dimensions before fact)
LOAD_TABLES = [
    ("dim_date", CLEAN_DIR / "dim_date.csv"),
    ("dim_airline", CLEAN_DIR / "dim_airline.csv"),
    ("dim_airport", CLEAN_DIR / "dim_airport.csv"),
    ("dim_delay_cause", CLEAN_DIR / "dim_delay_cause.csv"),
    ("fact_flights", CLEAN_DIR / "fact_flights.csv"),
]


def load_database(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA foreign_keys = ON;")
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    for table_name, csv_path in LOAD_TABLES:
        df = pd.read_csv(csv_path, keep_default_na=True)
        # Convert pandas NaN to None so SQLite inserts proper SQL NULLs
        df = df.where(pd.notnull(df), None)
        df.to_sql(table_name, conn, if_exists="append", index=False)
        count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"Loaded {table_name}: {count} rows")


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split queries.sql into (query_name, sql_statement) pairs using '-- QUERY: <name>' markers."""
    pattern = re.compile(r"^--\s*QUERY:\s*([A-Za-z0-9_]+)\s*$", re.MULTILINE)
    matches = list(pattern.finditer(sql_text))
    queries = []
    for i, match in enumerate(matches):
        name = match.group(1)
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip()
        if stmt:
            queries.append((name, stmt))
    return queries


def run_queries(conn: sqlite3.Connection) -> None:
    sql_text = QUERIES_PATH.read_text(encoding="utf-8")
    queries = parse_named_queries(sql_text)
    for name, stmt in queries:
        df = pd.read_sql_query(stmt, conn)
        out_file = OUT_DIR / f"{name}.csv"
        df.to_csv(out_file, index=False)
        print(f"Saved {out_file} ({len(df)} rows)")


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as conn:
        load_database(conn)
        run_queries(conn)
    print(f"\nAll queries executed successfully. Database saved at: {DB_PATH}")


if __name__ == "__main__":
    main()