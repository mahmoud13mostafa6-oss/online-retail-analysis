"""
Step 2 - run every SQL file in sql/ and save the answers.

Each .sql file in sql/ is one question. This script:
  1. opens data/retail.db,
  2. runs every query in filename order,
  3. prints the result as a table,
  4. saves the same result to results/<query name>.csv so step 3 can chart it.

Run it from the project root:   python scripts/02_run_queries.py
"""

import glob
import os
import sqlite3

import pandas as pd

DB_PATH = "data/retail.db"
SQL_DIR = "sql"
RESULTS_DIR = "results"


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    con = sqlite3.connect(DB_PATH)

    for path in sorted(glob.glob(os.path.join(SQL_DIR, "*.sql"))):
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as f:
            query = f.read()

        df = pd.read_sql_query(query, con)
        out = os.path.join(RESULTS_DIR, f"{name}.csv")
        df.to_csv(out, index=False)

        print(f"\n=== {name} ===")
        print(df.to_string(index=False))
        print(f"saved -> {out}")

    con.close()


if __name__ == "__main__":
    main()
