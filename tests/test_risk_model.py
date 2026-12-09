import pandas as pd
import pytest

from risk_model import (
    calculate_price_volatility,
    calculate_price_percentiles,
    calculate_maximum_prices,
    calculate_annual_cost_variation,
    calculate_annual_cost_risk,
    calculate_high_price_probability,
    calculate_risk_summary,
    validate_risk_input,
    run_risk_analysis,
    validate_annual_data_coverage
)

def test_calculate_price_volatility():
    df = pd.DataFrame({
        "region": ["NO1", "NO1"],
        "date": ["2024-01-01", "2024-01-01"],
        "NOK_per_kWh": [1.0, 3.0],
        "time_start": [
            "2024-01-01T00:00:00+01:00",
            "2024-01-01T01:00:00+01:00"
        ],
        "time_end": [
            "2024-01-01T01:00:00+01:00",
            "2024-01-01T01:15:00+01:00"
        ]
    })

    result = calculate_price_volatility(
        df, "2024-01-01", "2024-01-01"
    )

    assert result["NO1"] == pytest.approx(0.8)


def test_calculate_price_percentiles():
    df = pd.DataFrame({
        "region": ["NO1", "NO1", "NO1"],
        "date": ["2024-01-01"] * 3,
        "NOK_per_kWh": [1.0, 2.0, 10.0],
        "time_start": [
            "2024-01-01T00:00:00+01:00",
            "2024-01-01T03:00:00+01:00",
            "2024-01-01T05:00:00+01:00"
        ],
        "time_end": [
            "2024-01-01T03:00:00+01:00",
            "2024-01-01T05:00:00+01:00",
            "2024-01-01T05:15:00+01:00"
        ]
    })

    result = calculate_price_percentiles(
        df, "2024-01-01", "2024-01-01"
    )

    assert result["NO1"] == pytest.approx(2.0)

def test_calculate_maximum_prices():
    df = pd.DataFrame({
        "region": ["NO1", "NO1", "NO2", "NO2"],
        "date": ["2024-01-01"] * 4,
        "NOK_per_kWh": [1.0, 5.0, 2.0, 8.0]
    })

    result = calculate_maximum_prices(
        df, "2024-01-01", "2024-01-01"
    )

    assert result["NO1"] == pytest.approx(5.0)
    assert result["NO2"] == pytest.approx(8.0)


def test_calculate_annual_cost_variation():
    df = pd.DataFrame({
        "region": ["NO1"] * 4,
        "date": [
            "2022-01-01",
            "2023-01-01",
            "2024-01-01",
            "2025-01-01"
        ],
        "NOK_per_kWh": [2.0, 1.0, 0.5, 0.8],
        "time_start": [
            "2022-01-01T00:00:00+01:00",
            "2023-01-01T00:00:00+01:00",
            "2024-01-01T00:00:00+01:00",
            "2025-01-01T00:00:00+01:00"
        ],
        "time_end": [
            "2022-01-01T01:00:00+01:00",
            "2023-01-01T01:00:00+01:00",
            "2024-01-01T01:00:00+01:00",
            "2025-01-01T01:00:00+01:00"
        ]
    })

    result = calculate_annual_cost_variation(df, 100)

    assert result.loc["NO1", 2022] == pytest.approx(200_000_000)
    assert result.loc["NO1", 2023] == pytest.approx(100_000_000)
    assert result.loc["NO1", 2024] == pytest.approx(50_000_000)
    assert result.loc["NO1", 2025] == pytest.approx(80_000_000)

def test_calculate_annual_cost_risk():
    annual_costs = pd.DataFrame({
        2022: [20_000_000],
        2023: [40_000_000],
        2024: [20_000_000],
        2025: [40_000_000]
    }, index=["NO1"])

    result = calculate_annual_cost_risk(annual_costs)

    assert result.loc["NO1", "Minimum annual cost"] == pytest.approx(20_000_000)

    assert result.loc["NO1", "Maximum annual cost"] == pytest.approx(40_000_000)

    assert result.loc["NO1", "Annual cost range"] == pytest.approx(20_000_000)

    assert result.loc["NO1", "Annual cost standard deviation"] == pytest.approx(10_000_000)

def test_calculate_high_price_probability():
    df = pd.DataFrame({
        "region": ["NO1", "NO1"],
        "date": ["2024-01-01"] * 2,
        "NOK_per_kWh": [1.0, 3.0],
        "time_start": [
            "2024-01-01T00:00:00+01:00",
            "2024-01-01T01:00:00+01:00"
        ],
        "time_end": [
            "2024-01-01T01:00:00+01:00",
            "2024-01-01T01:15:00+01:00"
        ]
    })

    result = calculate_high_price_probability(
        df, "2024-01-01", "2024-01-01", 2.0
    )

    assert result["NO1"] == pytest.approx(20.0)

def test_calculate_risk_summary():
    df = pd.DataFrame({
        "region": ["NO1", "NO1"],
        "date": ["2024-01-01"] * 2,
        "NOK_per_kWh": [1.0, 3.0],
        "time_start": [
            "2024-01-01T00:00:00+01:00",
            "2024-01-01T01:00:00+01:00"
        ],
        "time_end": [
            "2024-01-01T01:00:00+01:00",
            "2024-01-01T01:15:00+01:00"
        ]
    })

    result = calculate_risk_summary(
        df, "2024-01-01", "2024-01-01", 2.0
    )

    assert result.loc["NO1", "Price volatility (NOK/kWh)"] == pytest.approx(0.8)

    assert result.loc["NO1", "95th percentile (NOK/kWh)"] == pytest.approx(3.0)

    assert result.loc["NO1", "Maximum price (NOK/kWh)"] == pytest.approx(3.0)

    assert result.loc["NO1", "High price frequency (%)"] == pytest.approx(20.0)

# Create valid sample data for validation tests
@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "region": ["NO1"],
        "date": ["2024-01-01"],
        "NOK_per_kWh": [1.0],
        "time_start": ["2024-01-01T00:00:00+01:00"],
        "time_end": ["2024-01-01T01:00:00+01:00"]
    })

def test_invalid_date(sample_data):
    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "invalid", "2024-01-01", 2.0
        )

def test_invalid_date_range(sample_data):
    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "2024-02-01", "2024-01-01", 2.0
        )

@pytest.mark.parametrize(
    "threshold",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_price_threshold(sample_data, threshold):
    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "2024-01-01", "2024-01-01",
            threshold
        )

def test_empty_analysis_period(sample_data):
    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "2030-01-01", "2030-12-31", 2.0
        )

def test_invalid_interval_duration(sample_data):
    sample_data["time_end"] = sample_data["time_start"]

    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "2024-01-01", "2024-01-01", 2.0
        )


def test_missing_electricity_prices(sample_data):
    sample_data["NOK_per_kWh"] = float("nan")

    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, "2024-01-01", "2024-01-01", 2.0
        )


@pytest.fixture
def complete_annual_data():
    dates = pd.date_range(
        "2022-01-01", "2025-12-31", freq="D"
    ).strftime("%Y-%m-%d")

    frames = []

    for region in ["NO1", "NO2", "NO3", "NO4", "NO5"]:
        frames.append(pd.DataFrame({
            "region": region,
            "date": dates,
            "NOK_per_kWh": 1.0,
            "time_start": dates + "T00:00:00+01:00",
            "time_end": dates + "T01:00:00+01:00"
        }))

    return pd.concat(frames, ignore_index=True)


def test_run_risk_analysis(complete_annual_data):
    results = run_risk_analysis(
        complete_annual_data,
        "2022-01-01", "2025-12-31",
        100, 2.0
    )

    assert set(results.keys()) == {
        "price_risk",
        "annual_costs",
        "annual_cost_risk"
    }

    assert len(results["price_risk"]) == 5

    assert results["price_risk"].loc[
        "NO1", "Price volatility (NOK/kWh)"
    ] == pytest.approx(0.0)

    assert results["annual_costs"].loc[
        "NO1", 2022
    ] == pytest.approx(100_000_000)

    assert results["annual_cost_risk"].loc[
        "NO1", "Annual cost range"
    ] == pytest.approx(0.0)


def test_complete_annual_data_coverage(complete_annual_data):
    validate_annual_data_coverage(complete_annual_data)


def test_incomplete_annual_data_coverage(complete_annual_data):
    incomplete_data = complete_annual_data.iloc[1:]

    with pytest.raises(ValueError, match="Incomplete daily data"):
        validate_annual_data_coverage(incomplete_data)


def test_missing_region(complete_annual_data):
    incomplete_data = complete_annual_data[
        complete_annual_data["region"] != "NO5"
    ]

    with pytest.raises(ValueError, match="Incomplete daily data"):
        validate_annual_data_coverage(incomplete_data)

@pytest.mark.parametrize(
    "invalid_date",
    ["01.01.2024", "2024/01/01", "2024-1-1"]
)
def test_invalid_date_format(sample_data, invalid_date):
    with pytest.raises(ValueError):
        validate_risk_input(
            sample_data, invalid_date, "2024-12-31", 2.0
        )