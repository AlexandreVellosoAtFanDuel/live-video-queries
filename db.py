import os

import psycopg
from dotenv import load_dotenv

# Values come from the environment; a local .env file (git-ignored) is loaded if present.
load_dotenv()


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"{name} is not set (export it or put it in .env, see .env.example)")
    return value


def connect():
    conn = psycopg.connect(
        host=required_env("DATABASE_HOST"),
        port=os.environ.get("DATABASE_PORT", "5432"),
        dbname=required_env("DATABASE_NAME"),
        user=required_env("DATABASE_USER"),
        password=required_env("DATABASE_PASSWORD"),
        connect_timeout=10,
    )
    with conn.cursor() as cur:
        # Some queries leave out the DATA_VIDEO prefix.
        cur.execute("SET search_path TO data_video, public")
    return conn


def run_queries(queries):
    """Run all queries in one transaction: commit if every one succeeds, roll back otherwise."""
    with connect() as conn:  # commits on success, rolls back on exception
        with conn.cursor() as cur:
            for query in queries:
                print(query.strip())
                cur.execute(query)
                if cur.description:
                    print_rows(cur)
                else:
                    print(f"-- {cur.rowcount} row(s) affected\n")


def print_rows(cur):
    columns = [c.name for c in cur.description]
    rows = cur.fetchall()
    if not rows:
        print("-- no rows\n")
        return
    for row in rows:
        for name, value in zip(columns, row):
            if value is not None:
                print(f"   {name} = {value}")
        print()
    print(f"-- {len(rows)} row(s)\n")
