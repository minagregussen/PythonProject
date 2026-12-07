import pandas as pd
from pathlib import Path
import math


# Load electricity price data
def load_data():
    file_path = Path(__file__).parent / "data" / "electricity_prices.csv"
    if not file_path.exists():
        print("Full data not found, using test data instead.")
        file_path = Path(__file__).parent / "data" / "electricity_prices_test.csv"
    df = pd.read_csv(file_path)
    return df
from pathlib import Path
import math


# Load electricity price data
def load_data():
    file_path = Path(__file__).parent / "data" / "electricity_prices.csv"
    df = pd.read_csv(file_path)
    return df


# Calculate average electricity prices

def calculate_average_prices(df, start_date, end_date):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    days = df["date"].nunique()
    if days < 365:
        print(f"Warning: only {days} days of data, the annual cost is an estimate.")


    df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
    df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

    df["duration_hours"] = (
        df["time_end"] - df["time_start"]
    ).dt.total_seconds() / 3600

    df["weighted_price"] = df["NOK_per_kWh"] * df["duration_hours"]

    average_prices = (
        df.groupby("region")["weighted_price"].sum()
        / df.groupby("region")["duration_hours"].sum()
    )

    return average_prices



# Get user input
def get_user_input():
    while True:
        try:
            annual_consumption = float(
                input("Enter annual electricity consumption (GWh): ").replace(",", ".")
            )

            if not math.isfinite(annual_consumption) or annual_consumption <= 0:
                print("Please enter a positive number.")
            else:
                return annual_consumption

        except ValueError:
            print("Invalid input. Please enter a number.")


# Calculate annual electricity costs
def calculate_annual_costs(average_prices, annual_consumption):
    if not math.isfinite(annual_consumption) or annual_consumption <= 0:
        raise ValueError("Consumption must be a positive number.")

    consumption_kwh = annual_consumption * 1_000_000

    annual_costs = average_prices * consumption_kwh

    return annual_costs.sort_values()


# Recommend cheapest region
def recommend_region(annual_costs):
    cheapest_region = annual_costs.idxmin()
    cheapest_cost = annual_costs.min()

    return cheapest_region, cheapest_cost


# Calculate cost differences
def calculate_cost_difference(annual_costs):
    cheapest_cost = annual_costs.min()

    cost_difference = annual_costs - cheapest_cost

    return cost_difference


# Main program
if __name__ == "__main__":
    df = load_data()

    print(df.head())
    print("Number of observations:", len(df))
    print("Missing values:", df.isnull().sum())

    start_date = "2022-01-01"
    end_date = "2025-12-31"

    average_prices = calculate_average_prices(df, start_date, end_date)

    ranking = average_prices.sort_values()

    print("Average electricity prices (NOK/kWh):")
    print(ranking)

    annual_consumption = get_user_input()

    annual_costs = calculate_annual_costs(average_prices, annual_consumption)

    print("Estimated annual electricity costs (NOK):")
    print(annual_costs.map(lambda x: f"{x:,.2f}"))

    cheapest_region, cheapest_cost = recommend_region(annual_costs)

    print("Recommended region:", cheapest_region)
    print(f"Estimated annual cost: {cheapest_cost:,.2f} NOK")

    cost_difference = calculate_cost_difference(annual_costs)

    print("Additional annual cost compared to cheapest region:")
    print(cost_difference.map(lambda x: f"{x:,.2f}"))


    # Sensitivity analysis excluding DST transition days
    dst_dates = [
        "2022-10-30",
        "2023-10-29",
        "2024-10-27",
        "2025-10-26"
    ]

    filtered_df = df[~df["date"].isin(dst_dates)]

    adjusted_prices = calculate_average_prices(
        filtered_df, start_date, end_date
    )

    adjusted_costs = calculate_annual_costs(
        adjusted_prices, annual_consumption
    )

    print("Sensitivity analysis:")
    print(adjusted_costs.map(lambda x: f"{x:,.2f}"))

    print("Difference from original results (NOK):")
    print((adjusted_costs - annual_costs).map(lambda x: f"{x:,.2f}"))

    print("Recommended region after excluding DST days:")
    print(adjusted_costs.idxmin())


# Calculate average electricity prices

def calculate_average_prices(df, start_date, end_date):
    df = df[df["date"].between(start_date, end_date)].copy()

    if df.empty:
        raise ValueError("No data available for the selected period.")

    days = df["date"].nunique()
    if days < 365:
        print(f"Warning: only {days} days of data, the annual cost is an estimate.")
    
    
    df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
    df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

    df["duration_hours"] = (
        df["time_end"] - df["time_start"]
    ).dt.total_seconds() / 3600

    df["weighted_price"] = df["NOK_per_kWh"] * df["duration_hours"]

    average_prices = (
        df.groupby("region")["weighted_price"].sum()
        / df.groupby("region")["duration_hours"].sum()
    )

    return average_prices



# Get user input
def get_user_input():
    while True:
        try:
            annual_consumption = float(
                input("Enter annual electricity consumption (GWh): ").replace(",", ".")
            )

            if not math.isfinite(annual_consumption) or annual_consumption <= 0:
                print("Please enter a positive number.")
            else:
                return annual_consumption

        except ValueError:
            print("Invalid input. Please enter a number.")


# Calculate annual electricity costs
def calculate_annual_costs(average_prices, annual_consumption):
    if not math.isfinite(annual_consumption) or annual_consumption <= 0:
        raise ValueError("Consumption must be a positive number.")

    consumption_kwh = annual_consumption * 1_000_000

    annual_costs = average_prices * consumption_kwh

    return annual_costs.sort_values()


# Recommend cheapest region
def recommend_region(annual_costs):
    cheapest_region = annual_costs.idxmin()
    cheapest_cost = annual_costs.min()

    return cheapest_region, cheapest_cost


# Calculate cost differences
def calculate_cost_difference(annual_costs):
    cheapest_cost = annual_costs.min()

    cost_difference = annual_costs - cheapest_cost

    return cost_difference


# Main program
if __name__ == "__main__":
    df = load_data()

    print(df.head())
    print("Number of observations:", len(df))
    print("Missing values:", df.isnull().sum())

    start_date = "2022-01-01"
    end_date = "2025-12-31"

    average_prices = calculate_average_prices(df, start_date, end_date)

    ranking = average_prices.sort_values()

    print("Average electricity prices (NOK/kWh):")
    print(ranking)

    annual_consumption = get_user_input()

    annual_costs = calculate_annual_costs(average_prices, annual_consumption)

    print("Estimated annual electricity costs (NOK):")
    print(annual_costs.map(lambda x: f"{x:,.2f}"))

    cheapest_region, cheapest_cost = recommend_region(annual_costs)

    print("Recommended region:", cheapest_region)
    print(f"Estimated annual cost: {cheapest_cost:,.2f} NOK")

    cost_difference = calculate_cost_difference(annual_costs)

    print("Additional annual cost compared to cheapest region:")
    print(cost_difference.map(lambda x: f"{x:,.2f}"))


    # Sensitivity analysis excluding DST transition days
    dst_dates = [
        "2022-10-30",
        "2023-10-29",
        "2024-10-27",
        "2025-10-26"
    ]

    filtered_df = df[~df["date"].isin(dst_dates)]

    adjusted_prices = calculate_average_prices(
        filtered_df, start_date, end_date
    )

    adjusted_costs = calculate_annual_costs(
        adjusted_prices, annual_consumption
    )

    print("Sensitivity analysis:")
    print(adjusted_costs.map(lambda x: f"{x:,.2f}"))

    print("Difference from original results (NOK):")
    print((adjusted_costs - annual_costs).map(lambda x: f"{x:,.2f}"))

    print("Recommended region after excluding DST days:")
    print(adjusted_costs.idxmin())

