import pandas as pd
from pathlib import Path
import math

file_path = Path(__file__).parent / "data" / "electricity_prices_test.csv"

df = pd.read_csv(file_path)

print(df.head())
print("Number of observations:", len(df))
print("Missing values:", df.isnull().sum())

# Select analysis period
df = df[df["date"].between("2024-01-01", "2024-01-31")]

# Calculate average electricity prices
average_prices = df.groupby("region")["NOK_per_kWh"].mean()

# Rank electricity price regions
ranking = average_prices.sort_values()

# Display results
print("Average electricity prices (NOK/kWh):")
print(ranking)

while True:
    try:
        annual_consumption = float(
            input("Enter annual electricity consumption (GWh): ").replace(",", ".")
        )

        if not math.isfinite(annual_consumption) or annual_consumption <= 0:
            print("Please enter a positive number.")
        else:
            break

    except ValueError:
        print("Invalid input. Please enter a number.")

consumption_kwh = annual_consumption * 1_000_000

annual_costs = average_prices * consumption_kwh

annual_costs = annual_costs.sort_values()

print("Estimated annual electricity costs (NOK):")
print(annual_costs.map(lambda x: f"{x:,.2f}"))

cheapest_region = annual_costs.idxmin()
cheapest_cost = annual_costs.min()

print("Recommended region:", cheapest_region)
print(f"Estimated annual cost: {cheapest_cost:,.2f} NOK")

cost_difference = annual_costs - cheapest_cost

print("Additional annual cost compared to cheapest region:")
print(cost_difference.map(lambda x: f"{x:,.2f}"))