# Electricity price zones NO1-NO5: cost comparison
ITID4002 Programming for Managers, group portfolio 

## What it does
1. **Downloads** spot prices for the five Norwegian price zones (NO1-NO5), 2022-2025, from the hvakosterstrommen.no API.
2. **Validates** the data: date range, rows per zone and month, missing values and duplicates.
3. **Compares costs**: for a yearly consumption you type in (GWh), it shows the spot-price cost in each zone, the cheapest zone and the extra cost of the others.

## Files
| File | Purpose |
|---|---|
| `data/electricity_data_reader.py` | Downloads prices to `data/electricity_prices.csv` (can be stopped and restarted) |
| `data/data_validation.py` | Checks the downloaded data |
| `data/electricity_prices_test.csv` | Small sample data, so the program runs without the full download |
| `cost_model.py` | Cost comparison between zones |
| `requirements.txt` | Python libraries needed |

## How to install
    pip install -r requirements.txt

## How to run
    python data/electricity_data_reader.py   # optional, about 2-3 hours
    python data/data_validation.py
    python cost_model.py                     # type e.g. 2,5 when asked

## Assumptions and limitations
- Only the spot price is counted. Grid tariff, fees and VAT are not included.
- Consumption is assumed to be spread evenly over the year.
- From 1 Oct 2025 prices are per 15 minutes. The cost model averages per day first so every day counts equally.
- The sample file contains only part of the data (Jan-May 2022 and Jan 2024). The program prints a warning when a period has less than a full year.

## Data source
hvakosterstrommen.no API: https://www.hvakosterstrommen.no/strompris-api
