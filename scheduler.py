import pandas as pd
from pathlib import Path

file_path = Path(__file__).parent / "data" / "electricity_prices_test.csv"
df = pd.read_csv(file_path)

# Choose zone, day and how many hours the job needs
region = "NO1"
date = "2024-01-15"
hours_needed = 4

# Keep only that zone and day
day = df[(df["region"] == region) & (df["date"] == date)]

# Sort from cheapest to most expensive and take the cheapest hours
cheapest = day.sort_values("NOK_per_kWh").head(hours_needed)

print(f"Cheapest {hours_needed} hours in {region} on {date}:")
print(cheapest[["time_start", "NOK_per_kWh"]])
print(f"Average price: {cheapest['NOK_per_kWh'].mean():.3f} NOK/kWh")
print(f"Day average:   {day['NOK_per_kWh'].mean():.3f} NOK/kWh")