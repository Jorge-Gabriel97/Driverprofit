from calendar import monthrange
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")

def money(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)

def classify_day(net_profit, goal):
    net_profit, goal = Decimal(str(net_profit)), Decimal(str(goal))
    if net_profit < 0:
        return "PREJUÍZO"
    if net_profit == 0:
        return "IMPRODUTIVO"
    if net_profit < goal:
        return "POUCO PRODUTIVO"
    return "PRODUTIVO"

def calculate_day(data, daily_rent, daily_goal):
    km = Decimal(str(data["km_end"])) - Decimal(str(data["km_start"]))
    if km < 0:
        raise ValueError("Quilometragem final inferior à inicial.")
    efficiency = Decimal(str(data["km_per_liter"]))
    fuel_price = Decimal(str(data["fuel_price"]))
    if efficiency <= 0 or fuel_price <= 0:
        raise ValueError("Consumo médio e preço por litro devem ser maiores que zero.")
    liters = km / efficiency
    fuel_cost = money(liters * fuel_price)
    rent = money(daily_rent)
    other = money(data["other_expenses"])
    revenue = money(data["revenue"])
    net = money(revenue - fuel_cost - rent - other)
    return {
        "km_driven": float(km),
        "liters_consumed": float(liters),
        "fuel_cost": float(fuel_cost),
        "net_profit": float(net),
        "status": classify_day(net, daily_goal),
        "revenue_per_km": float(revenue / km) if km > 0 else 0.0,
        "net_per_km": float(net / km) if km > 0 else 0.0,
        "revenue_per_hour": float(revenue / Decimal(str(data["hours"]))) if Decimal(str(data["hours"])) > 0 else 0.0,
    }

def month_summary(records, year, month, today, daily_rent, daily_goal):
    days_in_month = monthrange(year, month)[1]
    # Para o mês atual, provisiona aluguel somente até hoje; meses passados, o mês inteiro.
    elapsed_days = min(today.day, days_in_month) if (year, month) == (today.year, today.month) else days_in_month
    if (year, month) > (today.year, today.month):
        elapsed_days = 0
    revenue = sum((Decimal(str(r["revenue"])) for r in records), Decimal("0"))
    fuel = sum((Decimal(str(r["fuel_cost"])) for r in records), Decimal("0"))
    other = sum((Decimal(str(r["other_expenses"])) for r in records), Decimal("0"))
    km = sum((Decimal(str(r["km_driven"])) for r in records), Decimal("0"))
    worked = len(records)
    rent = Decimal(str(daily_rent)) * elapsed_days
    net = revenue - fuel - rent - other
    productive = sum(1 for r in records if r["status"] == "PRODUTIVO")
    return {
        "revenue": money(revenue), "fuel_cost": money(fuel), "other_expenses": money(other),
        "km": km, "worked_days": worked, "productive_days": productive,
        "rent_cost": money(rent), "net_profit": money(net),
        "goal_total": money(Decimal(str(daily_goal)) * worked),
        "full_month_rent": money(Decimal(str(daily_rent)) * days_in_month)
    }
