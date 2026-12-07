import pandas as pd
import pytest

from cost_model import calculate_annual_costs


def test_calculate_annual_costs():
    average_prices = pd.Series({
        "NO1": 0.80,
        "NO2": 1.00,
        "NO3": 0.40,
        "NO4": 0.20,
        "NO5": 0.60
    })

    annual_consumption = 100

    result = calculate_annual_costs(
        average_prices, annual_consumption
    )

    assert result["NO1"] == pytest.approx(80_000_000)
    assert result["NO2"] == pytest.approx(100_000_000)
    assert result["NO3"] == pytest.approx(40_000_000)
    assert result["NO4"] == pytest.approx(20_000_000)
    assert result["NO5"] == pytest.approx(60_000_000)
