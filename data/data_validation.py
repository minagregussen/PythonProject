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


# Validate electricity price regions
expected_regions = {"NO1", "NO2", "NO3", "NO4", "NO5"}
actual_regions = set(df["region"].unique())

missing_regions = expected_regions - actual_regions
unexpected_regions = actual_regions - expected_regions

print("Missing regions:", missing_regions)
print("Unexpected regions:", unexpected_regions)

if actual_regions == expected_regions:
    print("Region validation passed.")
else:
    print("Region validation failed.")

# Validate that every day has all 5 regions
zones_per_day = df.groupby("date")["region"].nunique()
incomplete_days = zones_per_day[zones_per_day < 5]

print("Days with missing regions:", len(incomplete_days))

if incomplete_days.empty:
    print("Daily region validation passed.")
else:
    print("Daily region validation failed.")
    print(incomplete_days.head(10))

# Validate electricity price intervals
df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

df["duration_minutes"] = (
    df["time_end"] - df["time_start"]
).dt.total_seconds() / 60

print("Price interval distribution:")
print(df["duration_minutes"].value_counts().sort_index())

# Allow two-hour intervals during the transition to winter time
winter_time_transition = (
    (df["time_start"].dt.month == 10)
    & (df["time_start"].dt.day >= 25)
    & (df["time_start"].dt.dayofweek == 6)
    & (df["time_start"].dt.hour == 0)
    & (df["time_start"].dt.minute == 0)
)

valid_intervals = (
    df["duration_minutes"].isin([15, 60])
    | (
        (df["duration_minutes"] == 120)
        & winter_time_transition
    )
)

invalid_intervals = df[~valid_intervals]

print("Number of invalid intervals:", len(invalid_intervals))

if invalid_intervals.empty:
    print("Interval validation passed.")
else:
    print("Interval validation failed.")

print("Details of invalid intervals:")

print(invalid_intervals[
    ["region", "date", "time_start", "time_end", "duration_minutes"]
].to_string(index=False))


# Check for gaps and overlapping intervals
df = df.sort_values(["region", "time_start"])

df["previous_end"] = df.groupby("region")["time_end"].shift(1)

df["gap_minutes"] = (
    df["time_start"] - df["previous_end"]
).dt.total_seconds() / 60

gaps = df[df["gap_minutes"] > 0]
overlaps = df[df["gap_minutes"] < 0]

print("Number of gaps:", len(gaps))
print("Number of overlapping intervals:", len(overlaps))

print("Details of overlapping intervals:")

print(overlaps[
    ["region", "date", "time_start", "time_end",
     "previous_end", "gap_minutes"]
].to_string(index=False))

# Investigate duplicate timestamps
duplicates = df[df.duplicated(
    subset=["region", "time_start"],
    keep=False
)]

print("Details of duplicate observations:")

print(duplicates[
    ["region", "date", "time_start", "time_end", "NOK_per_kWh"]
].to_string(index=False))
