import pandas as pd
from pathlib import Path

def find_cheapest_block(
    day, hours_needed,
    earliest_start=0,
    latest_start=23,
    start_interval=1
):
    """Return the cheapest block of consecutive production hours."""

    if not isinstance(hours_needed, int) or not 1 <= hours_needed <= 24:
        raise ValueError("Production hours must be an integer from 1 to 24.")

    if hours_needed > len(day):
        raise ValueError(f"The day only has {len(day)} hours of data.")

    day = day.copy()

    day["start_utc"] = pd.to_datetime(day["time_start"], utc=True)
    day = day.sort_values("start_utc").reset_index(drop=True)

    if "time_end" in day.columns:
        end_utc = pd.to_datetime(day["time_end"], utc=True)

        durations = (
            end_utc - day["start_utc"]
        ).dt.total_seconds() / 3600

        if not durations.eq(1).all():
            raise ValueError("Irregular electricity price intervals.")

        gaps = day["start_utc"].diff().dropna()

    if not gaps.dt.total_seconds().eq(3600).all():
        raise ValueError("Electricity price intervals are not consecutive.")

    block_average = day["NOK_per_kWh"].rolling(hours_needed).mean()

    start_hours = (
        pd.to_datetime(day["time_start"], utc=True)
        .dt.tz_convert("Europe/Oslo")
        .dt.hour
        .shift(hours_needed - 1)
    )

    valid_starts = (
            (start_hours >= earliest_start)
            & (start_hours <= latest_start)
            & ((start_hours - earliest_start) % start_interval == 0)
    )

    block_average = block_average.where(valid_starts)

    if block_average.dropna().empty:
        raise ValueError("No feasible production shift found.")

    end = block_average.idxmin()

    return day.iloc[end - hours_needed + 1:end + 1].drop(
        columns=["start_utc"]
    )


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
    try:
        cheapest = find_cheapest_block(day, hours_needed)
    except ValueError as error:
        print(f"Scheduling unavailable: {error}")
        raise SystemExit(0)

    print(f"Cheapest {hours_needed} hours in {region} on {date}:")
    print(cheapest[["time_start", "NOK_per_kWh"]])
    print(f"Average price: {cheapest['NOK_per_kWh'].mean():.3f} NOK/kWh")
    print(f"Day average:   {day['NOK_per_kWh'].mean():.3f} NOK/kWh")
    daily_price = day["NOK_per_kWh"].mean()
    cheapest_price = cheapest["NOK_per_kWh"].mean()

    if daily_price > 0:
        saving = (1 - cheapest_price / daily_price) * 100
        print(f"Saving vs. day average: {saving:.1f} %")
    else:
        print("Relative saving unavailable: non-positive daily price.")

    # Compare with the normal shift start at 06:00
    day = day.sort_values("time_start").reset_index(drop=True)
    if 6 + hours_needed <= len(day):
        standard = day.iloc[6 : 6 + hours_needed]
        standard_price = standard["NOK_per_kWh"].mean()
        print(f"Normal start 06:00: {standard_price:.3f} NOK/kWh")

        if standard_price > 0:
            saving_standard = (1 - cheapest_price / standard_price) * 100
            print(f"Saving vs. normal start: {saving_standard:.1f} %")
        else:
            print("Relative saving unavailable: non-positive standard price.")
    else:
        print("A shift this long cannot start at 06:00 and end the same day.")
