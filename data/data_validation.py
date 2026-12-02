import pandas as pd
from pathlib import Path

file_path = Path(__file__).parent / "electricity_prices.csv"

df = pd.read_csv(file_path)

print("First date:", df["date"].min())
print("Last date:", df["date"].max())
print("Number of observations:", len(df))

print(df.groupby("region").size())

df["date"] = pd.to_datetime(df["date"])

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

print(df.groupby(["year", "month", "region"]).size())

print("Missing values:")
print(df.isnull().sum())

print("Duplicates:")
print(df.duplicated(subset=["region", "time_start"]).sum())