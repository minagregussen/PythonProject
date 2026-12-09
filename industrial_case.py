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


if __name__ == "__main__":
    parameters = load_production_parameters()
    production = calculate_production(parameters)

    annual_consumption = production["total_annual_energy_gwh"]

    print("Industrial case: Moelven Mjosbruket")
    print(f"Estimated annual consumption: {annual_consumption:.2f} GWh")



    # Load historical electricity prices
    df = load_data()

    start_date = "2022-01-01"
    end_date = "2025-12-31"

    # Calculate annual electricity costs by region
    average_prices = calculate_average_prices(
        df, start_date, end_date
    )

    annual_costs = calculate_annual_costs(
        average_prices, annual_consumption
    )

    print("\nEstimated annual electricity costs (NOK):")
    print(annual_costs.to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))



    # Calculate electricity price and annual cost risk
    price_threshold = 2.0

    risk_results = run_risk_analysis(
        df,
        start_date,
        end_date,
        annual_consumption,
        price_threshold
    )

    print("\nElectricity price risk:")
    print(risk_results["price_risk"].round(4).to_string())

    print("\nHistorical annual electricity costs (NOK):")
    print(risk_results["annual_costs"].to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))

    print("\nAnnual cost risk (NOK):")
    print(risk_results["annual_cost_risk"].to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))

    # Summarize the location analysis
    cheapest_region = annual_costs.idxmin()
    most_expensive_region = annual_costs.idxmax()

    potential_savings = (
        annual_costs.max() - annual_costs.min()
    )

    savings_percentage = (
        potential_savings / annual_costs.max()
    ) * 100

    print("\nLocation analysis summary:")
    print(f"Recommended region: {cheapest_region}")
    print(f"Most expensive region: {most_expensive_region}")
    print(f"Annual cost difference: {potential_savings:,.2f} NOK")
    print(f"Relative cost difference: {savings_percentage:.2f}%")