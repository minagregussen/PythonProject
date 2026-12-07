import pandas as pd
import pytest

from cost_model import (
    calculate_annual_costs,
    calculate_average_prices,
    recommend_region,
    calculate_cost_difference
)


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

def test_calculate_average_prices():
    df = pd.DataFrame({
        "region": ["NO1", "NO1"],
        "date": ["2024-01-01", "2024-01-01"],
        "NOK_per_kWh": [1.0, 2.0],
        "time_start": [
            "2024-01-01T00:00:00+01:00",
            "2024-01-01T01:00:00+01:00"
        ],
        "time_end": [
            "2024-01-01T01:00:00+01:00",
            "2024-01-01T01:15:00+01:00"
        ]
    })

    result = calculate_average_prices(
        df, "2024-01-01", "2024-01-01"
    )

    assert result["NO1"] == pytest.approx(1.2)

def test_cost_ranking():
    average_prices = pd.Series({
        "NO1": 0.80,
        "NO2": 1.00,
        "NO4": 0.20
    })

    result = calculate_annual_costs(average_prices, 100)

    assert list(result.index) == ["NO4", "NO1", "NO2"]


def test_recommend_region():
    annual_costs = pd.Series({
        "NO1": 80_000_000,
        "NO2": 100_000_000,
        "NO4": 20_000_000
    })

    region, cost = recommend_region(annual_costs)

    assert region == "NO4"
    assert cost == pytest.approx(20_000_000)


def test_calculate_cost_difference():
    annual_costs = pd.Series({
        "NO1": 80_000_000,
        "NO2": 100_000_000,
        "NO4": 20_000_000
    })

    result = calculate_cost_difference(annual_costs)

    assert result["NO1"] == pytest.approx(60_000_000)
    assert result["NO2"] == pytest.approx(80_000_000)
    assert result["NO4"] == pytest.approx(0)


def test_negative_consumption():
    average_prices = pd.Series({"NO1": 0.80})

    with pytest.raises(ValueError):
        calculate_annual_costs(average_prices, -100)


def test_zero_consumption():
    average_prices = pd.Series({"NO1": 0.80})

    with pytest.raises(ValueError):
        calculate_annual_costs(average_prices, 0)


def test_infinite_consumption():
    average_prices = pd.Series({"NO1": 0.80})

    with pytest.raises(ValueError):
        calculate_annual_costs(average_prices, float("inf"))


def test_nan_consumption():
    average_prices = pd.Series({"NO1": 0.80})

    with pytest.raises(ValueError):
        calculate_annual_costs(average_prices, float("nan"))


def test_empty_analysis_period():
    df = pd.DataFrame({
        "date": ["2024-01-01"],
        "region": ["NO1"],
        "NOK_per_kWh": [0.80]
    })

    with pytest.raises(ValueError):
        calculate_average_prices(
            df, "2025-01-01", "2025-01-31"
        )
