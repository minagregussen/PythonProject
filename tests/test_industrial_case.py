import pytest

from production_model import (
    load_production_parameters,
    calculate_production
)

from cost_model import (
    load_data,
    calculate_average_prices,
    calculate_annual_costs
)

from risk_model import run_risk_analysis


def test_industrial_case():
    parameters = load_production_parameters()
    production = calculate_production(parameters)

    consumption = production["total_annual_energy_gwh"]

    assert consumption == pytest.approx(11.25)

    df = load_data()

    start_date = "2022-01-01"
    end_date = "2025-12-31"

    average_prices = calculate_average_prices(
        df, start_date, end_date
    )

    annual_costs = calculate_annual_costs(
        average_prices, consumption
    )

    risk_results = run_risk_analysis(
        df, start_date, end_date, consumption, 2.0
    )

    assert len(annual_costs) == 5
    assert annual_costs.idxmin() == "NO4"

    assert len(risk_results["price_risk"]) == 5
    assert len(risk_results["annual_costs"]) == 5
    assert len(risk_results["annual_cost_risk"]) == 5