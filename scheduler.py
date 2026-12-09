import pandas as pd
from pathlib import Path


def find_cheapest_block(day, hours_needed):
    """Return the cheapest block of hours in a row for one day.

    day: the price rows for one zone and one date.
    hours_needed: how many hours the job must run without stopping.
    """
    if hours_needed > len(day):
        raise ValueError(f"The day only has {len(day)} hours of data.")
    day = day.sort_values("time_start").reset_index(drop=True)
    block_average = day["NOK_per_kWh"].rolling(hours_needed).mean()
    end = block_average.idxmin()
    return day.iloc[end - hours_needed + 1 : end + 1]


if __name__ == "__main__":
    file_path = Path(__file__).parent / "data" / "electricity_prices.csv"
    if not file_path.exists():
        print("Full data not found, using test data instead.")
        file_path = Path(__file__).parent / "data" / "electricity_prices_test.csv"
    df = pd.read_csv(file_path)

    # Ask the user for zone, day and how many hours the job needs
    while True:
        region = input("Zone (NO1-NO5): ").strip().upper()
        if region in ["NO1", "NO2", "NO3", "NO4", "NO5"]:
            break
        print("Please type NO1, NO2, NO3, NO4 or NO5.")

    while True:
        date = input("Date (YYYY-MM-DD), e.g. 2024-01-15: ").strip()
        try:
            date = pd.Timestamp(date).strftime("%Y-%m-%d")
            has_data = ((df["region"] == region) & (df["date"] == date)).any()
            if has_data:
                break
            print(f"No price data for {region} on {date}. Try another date.")
        except ValueError:
            print("Invalid date. Use the format YYYY-MM-DD.")

    while True:
        try:
            hours_needed = int(input("Hours the job needs (1-24), e.g. 16 for one shift: "))
            if 1 <= hours_needed <= 24:
                break
            print("Please enter a number from 1 to 24.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")

    # Keep only that zone and day, then find the cheapest block
    day = df[(df["region"] == region) & (df["date"] == date)]
    cheapest = find_cheapest_block(day, hours_needed)

    print(f"Cheapest {hours_needed} hours in {region} on {date}:")
    print(cheapest[["time_start", "NOK_per_kWh"]])
    print(f"Average price: {cheapest['NOK_per_kWh'].mean():.3f} NOK/kWh")
    print(f"Day average:   {day['NOK_per_kWh'].mean():.3f} NOK/kWh")
    saving = (1 - cheapest["NOK_per_kWh"].mean() / day["NOK_per_kWh"].mean()) * 100
    print(f"Saving vs. day average: {saving:.1f} %")

    # Compare with the normal shift start at 06:00
    day = day.sort_values("time_start").reset_index(drop=True)
    if 6 + hours_needed <= len(day):
        standard = day.iloc[6 : 6 + hours_needed]
        standard_price = standard["NOK_per_kWh"].mean()
        saving_standard = (1 - cheapest["NOK_per_kWh"].mean() / standard_price) * 100
        print(f"Normal start 06:00:   {standard_price:.3f} NOK/kWh")
        print(f"Saving vs. normal start: {saving_standard:.1f} %")
    else:
        print("A shift this long cannot start at 06:00 and end the same day.")
        
