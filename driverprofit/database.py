import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "driverprofit.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                daily_rent REAL NOT NULL DEFAULT 50,
                daily_goal REAL NOT NULL DEFAULT 150,
                km_per_liter REAL NOT NULL DEFAULT 10,
                fuel_price REAL NOT NULL DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_records (
                work_date TEXT PRIMARY KEY,
                km_start REAL NOT NULL,
                km_end REAL NOT NULL,
                km_driven REAL NOT NULL,
                revenue REAL NOT NULL,
                hours REAL NOT NULL,
                rides INTEGER NOT NULL,
                km_per_liter REAL NOT NULL,
                fuel_price REAL NOT NULL,
                liters_consumed REAL NOT NULL,
                fuel_cost REAL NOT NULL,
                other_expenses REAL NOT NULL,
                net_profit REAL NOT NULL,
                status TEXT NOT NULL,
                notes TEXT
            )
        """)
        conn.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")
