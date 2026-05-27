from pathlib import Path
import sqlite3
import pandas as pd

DATA_DIR = Path("data")
CSV_PATH = DATA_DIR / "customers.csv"
DB_PATH = DATA_DIR / "churn.db"

if not CSV_PATH.exists():
    raise FileNotFoundError("Run generate_data.py before building the database.")

customers = pd.read_csv(CSV_PATH)

with sqlite3.connect(DB_PATH) as connection:
    customers.to_sql("customers", connection, if_exists="replace", index=False)

    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_customer_segment ON customers(customer_segment)",
        "CREATE INDEX IF NOT EXISTS idx_plan_type ON customers(plan_type)",
        "CREATE INDEX IF NOT EXISTS idx_contract_type ON customers(contract_type)",
        "CREATE INDEX IF NOT EXISTS idx_risk_level ON customers(risk_level)",
        "CREATE INDEX IF NOT EXISTS idx_churned ON customers(churned)"
    ]

    for query in indexes:
        connection.execute(query)

print("Created data/churn.db.")
