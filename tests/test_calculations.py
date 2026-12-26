from decimal import Decimal
from driverprofit.calculations import calculate_day, classify_day

def test_daily_profit_and_fuel():
    data = {
        "km_start": 100, "km_end": 200, "revenue": 300, "hours": 8,
        "rides": 12, "km_per_liter": 10, "fuel_price": 6,
        "other_expenses": 0
    }
    result = calculate_day(data, Decimal("50"), Decimal("150"))
    assert result["liters_consumed"] == 10
    assert result["fuel_cost"] == 60
    assert result["net_profit"] == 190
    assert result["status"] == "PRODUTIVO"

def test_classification_boundaries():
    assert classify_day(-1, 150) == "PREJUÍZO"
    assert classify_day(0, 150) == "IMPRODUTIVO"
    assert classify_day(149.99, 150) == "POUCO PRODUTIVO"
    assert classify_day(150, 150) == "PRODUTIVO"
