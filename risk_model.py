import pandas as pd
import math
from cost_model import (
    load_data,
    calculate_average_prices,
    calculate_annual_costs
)


# Validate risk analysis parameters
def validate_risk_input(df, start_date, end_date, price_threshold):
    # Require a consistent date format
    for date in [start_date, end_date]:
        if not isinstance(date, str):
            raise ValueError("Dates must use YYYY-MM-DD format.")

        try:
            parsed_date = pd.Timestamp(date)
        except (ValueError, TypeError):
            raise ValueError("Invalid date format.")

        if pd.isna(parsed_date):
            raise ValueError("Invalid date format.")

        if parsed_date.strftime("%Y-%m-%d") != date:
            raise ValueError("Dates must use YYYY-MM-DD format.")
    try:
        start = pd.to_datetime(start_date, errors="raise")
        end = pd.to_datetime(end_date, errors="raise")

    except (ValueError, TypeError):
        raise ValueError("Invalid date format.")

    if pd.isna(start) or pd.isna(end):
        raise ValueError("Dates must not be empty.")

    if start > end:
        raise ValueError("Start date must not be after end date.")

    if not math.isfinite(price_threshold):
        raise ValueError("Price threshold must be a finite number.")

    dates = pd.to_datetime(df["date"])

    selected_data = df[dates.between(start, end)]

    if selected_data.empty:
        raise ValueError("No data available for the selected period.")

    if selected_data["NOK_per_kWh"].isnull().any():
        raise ValueError("Missing electricity prices.")

    if not selected_data["NOK_per_kWh"].map(math.isfinite).all():
        raise ValueError("Invalid electricity prices.")

    time_start = pd.to_datetime(
        selected_data["time_start"], utc=True
    )

    time_end = pd.to_datetime(
        selected_data["time_end"], utc=True
    )

    if time_start.isnull().any() or time_end.isnull().any():
        raise ValueError("Missing timestamps.")

    if (time_end <= time_start).any():
        raise ValueError("Invalid price interval duration.")


# Calculate time-weighted price volatility
def calculate_price_volatility(df, start_date, end_date):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
    df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

    df["duration_hours"] = (
        df["time_end"] - df["time_start"]
    ).dt.total_seconds() / 3600

    df["weighted_price"] = (
        df["NOK_per_kWh"] * df["duration_hours"]
    )

    average_prices = (
        df.groupby("region")["weighted_price"].sum()
        / df.groupby("region")["duration_hours"].sum()
    )

    df["average_price"] = df["region"].map(average_prices)

    df["weighted_squared_deviation"] = (
        (df["NOK_per_kWh"] - df["average_price"]) ** 2
        * df["duration_hours"]
    )

    variance = (
        df.groupby("region")["weighted_squared_deviation"].sum()
        / df.groupby("region")["duration_hours"].sum()
    )

    standard_deviation = variance ** 0.5

    return standard_deviation.sort_values()


# Calculate time-weighted 95th percentile
def calculate_price_percentiles(df, start_date, end_date):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
    df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

    df["duration_hours"] = (
        df["time_end"] - df["time_start"]
    ).dt.total_seconds() / 3600

    percentiles = {}

    for region, group in df.groupby("region"):
        group = group.sort_values("NOK_per_kWh").copy()

        group["cumulative_weight"] = (
            group["duration_hours"].cumsum()
            / group["duration_hours"].sum()
        )

        percentile = group.loc[
            group["cumulative_weight"] >= 0.95,
            "NOK_per_kWh"
        ].iloc[0]

        percentiles[region] = percentile

    return pd.Series(percentiles).sort_values()

# Calculate maximum electricity prices
def calculate_maximum_prices(df, start_date, end_date):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    maximum_prices = df.groupby("region")["NOK_per_kWh"].max()

    return maximum_prices.sort_values()


# Calculate historical annual electricity costs
def calculate_annual_cost_variation(df, annual_consumption):
    annual_results = {}

    for year in range(2022, 2026):
        start_date = f"{year}-01-01"
        end_date = f"{year}-12-31"

        average_prices = calculate_average_prices(
            df, start_date, end_date
        )

        annual_costs = calculate_annual_costs(
            average_prices, annual_consumption
        )

        annual_results[year] = annual_costs

    return pd.DataFrame(annual_results).sort_index()

# Calculate historical annual cost risk
def calculate_annual_cost_risk(annual_costs):
    risk_summary = pd.DataFrame({
        "Minimum annual cost": annual_costs.min(axis=1),
        "Maximum annual cost": annual_costs.max(axis=1),
        "Annual cost range": (
            annual_costs.max(axis=1)
            - annual_costs.min(axis=1)
        ),
        "Annual cost standard deviation": annual_costs.std(
            axis=1, ddof=0
        )
    })

    return risk_summary.sort_values("Annual cost range")


# Calculate historical frequency of high electricity prices
def calculate_high_price_probability(
    df, start_date, end_date, price_threshold
):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
    df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

    df["duration_hours"] = (
        df["time_end"] - df["time_start"]
    ).dt.total_seconds() / 3600

    df["high_price_hours"] = (
        (df["NOK_per_kWh"] > price_threshold)
        * df["duration_hours"]
    )

    probability = (
        df.groupby("region")["high_price_hours"].sum()
        / df.groupby("region")["duration_hours"].sum()
    ) * 100

    return probability.sort_values()


# Combine electricity price risk indicators
def calculate_risk_summary(
    df, start_date, end_date, price_threshold
):
    validate_risk_input(
        df, start_date, end_date, price_threshold
    )
    volatility = calculate_price_volatility(
        df, start_date, end_date
    )

    percentiles = calculate_price_percentiles(
        df, start_date, end_date
    )

    maximum_prices = calculate_maximum_prices(
        df, start_date, end_date
    )

    high_price_probability = calculate_high_price_probability(
        df, start_date, end_date, price_threshold
    )

    risk_summary = pd.DataFrame({
        "Price volatility (NOK/kWh)": volatility,
        "95th percentile (NOK/kWh)": percentiles,
        "Maximum price (NOK/kWh)": maximum_prices,
        "High price frequency (%)": high_price_probability
    })

    return risk_summary.sort_values(
        "Price volatility (NOK/kWh)"
    )


# Validate daily coverage for historical annual cost analysis
def validate_annual_data_coverage(df):
    dates = pd.to_datetime(df["date"]).dt.normalize()

    for year in range(2022, 2026):
        expected_dates = pd.date_range(
            start=f"{year}-01-01",
            end=f"{year}-12-31",
            freq="D"
        )

        for region in ["NO1", "NO2", "NO3", "NO4", "NO5"]:
            region_dates = dates[df["region"] == region]

            missing_dates = expected_dates.difference(
                region_dates
            )

            if not missing_dates.empty:
                raise ValueError(
                    f"Incomplete daily data for {region} "
                    f"in {year}: {len(missing_dates)} missing days."
                )

# Run complete electricity risk analysis
def run_risk_analysis(
    df, start_date, end_date,
    annual_consumption, price_threshold
):
    validate_annual_data_coverage(df)

    price_risk = calculate_risk_summary(
        df, start_date, end_date, price_threshold
    )

    annual_costs = calculate_annual_cost_variation(
        df, annual_consumption
    )

    annual_risk = calculate_annual_cost_risk(
        annual_costs
    )

    return {
        "price_risk": price_risk,
        "annual_costs": annual_costs,
        "annual_cost_risk": annual_risk
    }

def run_risk_analysis(
    df, start_date, end_date,
    annual_consumption, price_threshold
):
    price_risk = calculate_risk_summary(
        df, start_date, end_date, price_threshold
    )

    annual_costs = calculate_annual_cost_variation(
        df, annual_consumption
    )

    annual_risk = calculate_annual_cost_risk(
        annual_costs
    )

    return {
        "price_risk": price_risk,
        "annual_costs": annual_costs,
        "annual_cost_risk": annual_risk
    }

if __name__ == "__main__":
    df = load_data()

    while True:
        try:
            start_date = input(
                "Start date (YYYY-MM-DD): "
            ).strip()

            end_date = input(
                "End date (YYYY-MM-DD): "
            ).strip()

            annual_consumption = float(
                input("Annual electricity consumption (GWh): ")
            )

            price_threshold = float(
                input("High price threshold (NOK/kWh): ")
            )

            validate_risk_input(
                df, start_date, end_date, price_threshold
            )

            if not math.isfinite(annual_consumption) or annual_consumption <= 0:
                raise ValueError("Annual consumption must be positive and finite.")

            break

        except ValueError as error:
            print(f"Invalid input: {error}")

    volatility = calculate_price_volatility(
        df, start_date, end_date
    )

    print("Electricity price volatility (NOK/kWh):")
    print(volatility)

    percentiles = calculate_price_percentiles(
        df, start_date, end_date
    )

    print("95th percentile electricity prices (NOK/kWh):")
    print(percentiles)

    maximum_prices = calculate_maximum_prices(
        df, start_date, end_date
    )

    print("Maximum electricity prices (NOK/kWh):")
    print(maximum_prices)


    annual_cost_variation = calculate_annual_cost_variation(
        df, annual_consumption
    )

    print("Historical annual electricity costs (NOK):")
    print(annual_cost_variation.round(2))

    annual_cost_risk = calculate_annual_cost_risk(
        annual_cost_variation
    )

    print("Historical annual cost risk (NOK):")
    print(annual_cost_risk.to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))


    high_price_probability = calculate_high_price_probability(
        df, start_date, end_date, price_threshold
    )

    print(f"Historical frequency of prices above {price_threshold} NOK/kWh (%):")
    print(high_price_probability.round(2))

    risk_summary = calculate_risk_summary(
        df, start_date, end_date, price_threshold
    )

    print("Electricity price risk summary:")
    print(risk_summary.round(4).to_string())


    # Sensitivity analysis excluding days with timestamp anomalies
    affected_dates = [
        "2022-10-30",
        "2023-10-29",
        "2024-10-27",
        "2024-10-28",
        "2025-10-26"
    ]

    filtered_df = df[~df["date"].isin(affected_dates)]

    adjusted_risk = calculate_risk_summary(
        filtered_df, start_date, end_date, price_threshold
    )

    print("Risk sensitivity analysis:")
    print(adjusted_risk.round(4).to_string())

    print("Changes in risk indicators:")
    print((adjusted_risk - risk_summary).round(4).to_string())

    results = run_risk_analysis(
        df, start_date, end_date,
        annual_consumption, price_threshold
    )

    print("Available risk analysis results:")
    print(results.keys())
    validate_annual_data_coverage(df)
    print("Annual data coverage validated successfully.")

    # Sensitivity analysis of historical annual costs
    adjusted_annual_costs = calculate_annual_cost_variation(
        filtered_df, annual_consumption
    )

    adjusted_annual_risk = calculate_annual_cost_risk(
        adjusted_annual_costs
    )

    annual_risk_difference = (
        adjusted_annual_risk - results["annual_cost_risk"]
    )

    print("\nAdjusted annual cost risk:")
    print(adjusted_annual_risk.to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))

    print("\nChanges in annual cost risk (NOK):")
    print(annual_risk_difference.to_string(
        float_format=lambda x: f"{x:,.2f}"
    ))