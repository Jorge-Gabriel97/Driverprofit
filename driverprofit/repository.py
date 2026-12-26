from .database import get_connection

def get_settings():
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM settings WHERE id=1").fetchone()
        return dict(row)

def save_settings(daily_rent, daily_goal, km_per_liter, fuel_price):
    with get_connection() as conn:
        conn.execute("""UPDATE settings SET daily_rent=?, daily_goal=?, km_per_liter=?, fuel_price=? WHERE id=1""",
                     (daily_rent, daily_goal, km_per_liter, fuel_price))

def save_daily_record(data, result):
    with get_connection() as conn:
        conn.execute("""
        INSERT INTO daily_records (
            work_date, km_start, km_end, km_driven, revenue, hours, rides,
            km_per_liter, fuel_price, liters_consumed, fuel_cost, other_expenses,
            net_profit, status, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(work_date) DO UPDATE SET
            km_start=excluded.km_start, km_end=excluded.km_end, km_driven=excluded.km_driven,
            revenue=excluded.revenue, hours=excluded.hours, rides=excluded.rides,
            km_per_liter=excluded.km_per_liter, fuel_price=excluded.fuel_price,
            liters_consumed=excluded.liters_consumed, fuel_cost=excluded.fuel_cost,
            other_expenses=excluded.other_expenses, net_profit=excluded.net_profit,
            status=excluded.status, notes=excluded.notes
        """, (
            data["work_date"], data["km_start"], data["km_end"], result["km_driven"],
            data["revenue"], data["hours"], data["rides"], data["km_per_liter"],
            data["fuel_price"], result["liters_consumed"], result["fuel_cost"],
            data["other_expenses"], result["net_profit"], result["status"], data["notes"]
        ))

def get_month_records(year, month):
    prefix = f"{year:04d}-{month:02d}-"
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM daily_records WHERE work_date LIKE ? ORDER BY work_date", (prefix + "%",)).fetchall()
        return [dict(r) for r in rows]

def get_daily_records():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM daily_records ORDER BY work_date DESC").fetchall()
        return [dict(r) for r in rows]

def get_record_by_date(work_date):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM daily_records WHERE work_date=?", (work_date,)).fetchone()
        return dict(row) if row else None

def delete_record(work_date):
    with get_connection() as conn:
        conn.execute("DELETE FROM daily_records WHERE work_date=?", (work_date,))
